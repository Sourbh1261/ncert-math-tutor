"""
Phase 4: QLoRA fine-tuning of Qwen3-1.7B on each training style.

Trains one LoRA adapter per style. Run 4 times:
    python finetune_qlora.py --style raft
    python finetune_qlora.py --style con
    python finetune_qlora.py --style trust_align
    python finetune_qlora.py --style method_grounded

Each run takes ~20-40 minutes on RTX 3050 (4GB).
Output: adapters/qwen3_1.7b_{style}/  (LoRA weights)
"""

import argparse
import json
import os
import torch
from datasets import Dataset
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
    TrainingArguments,
)
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from trl import SFTConfig, SFTTrainer
import torch.nn.functional as F
from torch.utils.checkpoint import checkpoint

VALID_STYLES = ["raft", "con", "trust_align", "method_grounded", "plain_sft", "method_nolabels"]
MODEL_NAME = "Qwen/Qwen3-1.7B"


def _ce_sum(h, weight, target):
    return F.cross_entropy(F.linear(h.to(weight.dtype), weight).float(), target, reduction="sum")


class LowMemSFTTrainer(SFTTrainer):
    """Same objective as SFTTrainer with completion_only_loss=True (cross-entropy over the
    answer tokens, normalised exactly as the standard loss). Only the memory use differs: the
    output layer is applied to the answer positions only, in chunks that are recomputed in the
    backward pass, so the (sequence x vocabulary) logits tensor is never stored.
    Used with --low-mem (Llama-3.2-3B on a 4 GB GPU). test_lowmem.py checks it against the
    standard loss and gradients."""
    chunk_tokens = 256

    def compute_loss(self, model, inputs, return_outputs=False, num_items_in_batch=None):
        labels = inputs["labels"]
        if "completion_mask" in inputs:
            labels = labels.masked_fill(inputs["completion_mask"] == 0, -100)
        base = model.get_base_model() if hasattr(model, "get_base_model") else model
        extra = {k: inputs[k] for k in ("attention_mask", "position_ids") if k in inputs}
        hidden = base.model(input_ids=inputs["input_ids"], use_cache=False, **extra).last_hidden_state
        target = labels[:, 1:]
        keep = target != -100
        h, t = hidden[:, :-1, :][keep], target[keep]
        weight = base.lm_head.weight
        total = hidden.new_zeros((), dtype=torch.float32)
        for i in range(0, h.size(0), self.chunk_tokens):
            total = total + checkpoint(_ce_sum, h[i:i + self.chunk_tokens], weight,
                                       t[i:i + self.chunk_tokens], use_reentrant=False)
        # mirror transformers: sum / tokens-in-whole-accumulated-batch when the model accepts
        # loss kwargs, otherwise mean per micro-batch (Trainer then divides by accumulation steps)
        if self.model_accepts_loss_kwargs and num_items_in_batch is not None:
            if torch.is_tensor(num_items_in_batch):
                num_items_in_batch = num_items_in_batch.to(total.device)
            loss = total / num_items_in_batch
        else:
            loss = total / keep.sum().clamp(min=1)
        return (loss, None) if return_outputs else loss


def load_training_data(style):
    """Load JSONL training file for a given style."""
    path = f"train_{style}.jsonl"
    if not os.path.exists(path):
        raise FileNotFoundError(f"{path} not found. Run create_training_data.py first.")

    examples = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            entry = json.loads(line)
            examples.append(entry)

    print(f"Loaded {len(examples)} examples from {path}")
    return examples


LLAMA3_PROMPT = "<|start_header_id|>user<|end_header_id|>\n\n{user}<|eot_id|><|start_header_id|>assistant<|end_header_id|>\n\n"


GEMMA3_PROMPT = "<start_of_turn>user\n{user}<end_of_turn>\n<start_of_turn>model\n"
PROMPTS = {"llama3": (LLAMA3_PROMPT, "<|eot_id|>"), "gemma3": (GEMMA3_PROMPT, "<end_of_turn>")}


def template_for(model_name):
    m = model_name.lower()
    return "llama3" if "llama" in m else "gemma3" if "gemma" in m else "qwen3"


def format_for_training(examples, tokenizer, template="qwen3"):
    """Split each example into prompt (question + passages) and completion (the answer),
    both in Qwen3's chat format with thinking disabled. Loss is then computed only
    on the completion, so the model learns to answer, not to copy the passages.

    template="llama3"/"gemma3": the chat format written out by hand, with NO system block
    (the built-in Llama template inserts today's date, which would differ between training
    and evaluation). It is byte-for-byte the TEMPLATE in the Ollama Modelfile; the BOS token
    is added by the tokenizer here and by Ollama at evaluation time."""
    prompts, completions = [], []
    if template in PROMPTS:
        fmt, end = PROMPTS[template]
        for ex in examples:
            user, answer = ex["messages"][0]["content"], ex["messages"][-1]["content"]
            assert ex["messages"][0]["role"] == "user" and ex["messages"][-1]["role"] == "assistant"
            prompts.append(fmt.format(user=user))
            completions.append(answer + end)
        return prompts, completions
    for ex in examples:
        messages = ex["messages"]
        full = tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=False, enable_thinking=False)
        prompt = tokenizer.apply_chat_template(
            messages[:-1], tokenize=False, add_generation_prompt=True, enable_thinking=False)
        if not full.startswith(prompt):
            raise ValueError("Chat template mismatch: prompt is not a prefix of the full text")
        prompts.append(prompt)
        completions.append(full[len(prompt):].rstrip("\n"))
    return prompts, completions


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--style", required=True, choices=VALID_STYLES,
                        help="Training style: " + ", ".join(VALID_STYLES))
    parser.add_argument("--model", default=MODEL_NAME, help="HuggingFace model name")
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--lr", type=float, default=2e-4)
    parser.add_argument("--batch-size", type=int, default=1)
    parser.add_argument("--grad-accum", type=int, default=8,
                        help="Gradient accumulation steps (effective batch = batch_size × grad_accum)")
    parser.add_argument("--max-seq-len", type=int, default=2048)
    parser.add_argument("--lora-rank", type=int, default=16)
    parser.add_argument("--lora-alpha", type=int, default=32)
    parser.add_argument("--output-dir", default="adapters")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--tag", default="qwen3_1.7b", help="name prefix of the adapter folder")
    parser.add_argument("--low-mem", action="store_true",
                        help="memory-light loss + bf16 frozen embeddings (same objective); for 3B on 4 GB")
    args = parser.parse_args()

    style = args.style
    template = template_for(args.model)
    adapter_dir = os.path.join(args.output_dir, f"{args.tag}_{style}")
    print(f"\n{'='*60}")
    print(f"QLoRA Fine-tuning: {style}")
    print(f"Model: {args.model}  (chat template: {template})")
    print(f"Output: {adapter_dir}")
    print(f"{'='*60}\n")

    # ── 1. Load tokenizer ──
    print("Loading tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained(args.model, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    # ── 2. Load training data ──
    examples = load_training_data(style)
    prompts, completions = format_for_training(examples, tokenizer, template)
    if template in PROMPTS:
        print(f"  tokenizer eos = {tokenizer.eos_token!r}; completions end with {PROMPTS[template][1]!r}")

    # Check token lengths on ALL examples
    lengths = [len(tokenizer.encode(p + c)) for p, c in zip(prompts, completions)]
    too_long = sum(l > args.max_seq_len for l in lengths)
    print(f"Token length: avg {sum(lengths) / len(lengths):.0f}, max {max(lengths)} "
          f"(max_seq_len={args.max_seq_len}); over limit: {too_long}")
    if too_long:
        print(f"  WARNING: {too_long} examples will be truncated. Consider --max-seq-len {max(lengths)}")
    print("Sample prompt start:", repr(prompts[0][:120]))
    print("Sample completion (what the model learns to write):")
    print(completions[0][:300] + " ...")

    dataset = Dataset.from_dict({"prompt": prompts, "completion": completions})
    print(f"Dataset: {len(dataset)} examples")

    # ── 3. Load model in 4-bit ──
    print("Loading model in 4-bit quantization...")
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.bfloat16,
        bnb_4bit_use_double_quant=True,  # saves ~0.4GB
    )

    model = AutoModelForCausalLM.from_pretrained(
        args.model,
        quantization_config=bnb_config,
        device_map="auto",
        trust_remote_code=True,
        dtype=torch.bfloat16,
        # Gemma 3 is recommended to train with eager attention
        **({"attn_implementation": "eager"} if template == "gemma3" else {}),
    )
    model = prepare_model_for_kbit_training(model)
    if args.low_mem:
        # prepare_model_for_kbit_training casts the frozen embedding matrix to fp32. Cast it back
        # to bf16 (exact: the weights are bf16 to begin with). Saves ~0.8 GB for Llama-3.2-3B.
        emb = model.get_input_embeddings()
        emb.weight.data = emb.weight.data.to(torch.bfloat16)
        print("Low-memory mode: bf16 frozen embeddings + chunked answer-only loss")

    # Print GPU memory after model load
    if torch.cuda.is_available():
        mem = torch.cuda.memory_allocated() / 1024**3
        print(f"GPU memory after model load: {mem:.2f} GB")

    # ── 4. Configure LoRA ──
    print(f"Applying LoRA (rank={args.lora_rank}, alpha={args.lora_alpha})...")
    lora_config = LoraConfig(
        r=args.lora_rank,
        lora_alpha=args.lora_alpha,
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj",
                        "gate_proj", "up_proj", "down_proj"],
    )
    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()

    # ── 5. Training arguments ──
    # warmup = 10% of all optimizer steps (warmup_ratio was removed in transformers 5)
    import math
    total_steps = math.ceil(len(dataset) / (args.batch_size * args.grad_accum)) * args.epochs
    warmup_steps = max(1, int(0.1 * total_steps))
    print(f"Total optimizer steps: {total_steps}, warmup steps: {warmup_steps}")
    training_args = SFTConfig(
        max_length=args.max_seq_len,
        completion_only_loss=True,   # loss on the answer only
        output_dir=adapter_dir,
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch_size,
        gradient_accumulation_steps=args.grad_accum,
        learning_rate=args.lr,
        weight_decay=0.01,
        warmup_steps=warmup_steps,
        lr_scheduler_type="cosine",
        logging_steps=10,
        save_strategy="epoch",
        save_total_limit=2,
        bf16=True,   # RTX 30xx supports bf16; no gradient scaler needed
        fp16=False,
        gradient_checkpointing=True,
        gradient_checkpointing_kwargs={"use_reentrant": False},
        seed=args.seed,
        report_to="none",  # no wandb/tensorboard
        optim="paged_adamw_8bit",  # memory-efficient optimizer
        max_grad_norm=0.3,
        dataloader_pin_memory=False,  # save memory on Windows
    )

    # ── 6. Train ──
    print("Starting training...")
    trainer = (LowMemSFTTrainer if args.low_mem else SFTTrainer)(
        model=model,
        args=training_args,
        train_dataset=dataset,
        processing_class=tokenizer,
    )

    trainer.train()

    # ── 7. Save adapter ──
    print(f"\nSaving LoRA adapter to {adapter_dir}...")
    model.save_pretrained(adapter_dir)
    tokenizer.save_pretrained(adapter_dir)

    print(f"\n{'='*60}")
    print(f"DONE: {style} adapter saved to {adapter_dir}")
    print(f"{'='*60}")
    print(f"\nNext: merge adapter + convert to GGUF for Ollama")
    print(f"  python merge_and_export.py --style {style}")


if __name__ == "__main__":
    main()
