"""
Self-test for the --low-mem training mode in finetune_qlora.py (used for Llama-3.2-3B).

Builds a tiny randomly initialised Llama (same tokenizer, chat format and LoRA setup as the
real run), takes a real batch of your training data through TRL's own data pipeline, and
checks that LowMemSFTTrainer gives the SAME loss and the SAME LoRA gradients as the standard
SFTTrainer. Runs on the CPU in under a minute; uses no GPU memory.

Usage (from ncert_pilot/):  python test_lowmem.py
Prints PASS or FAIL (exit code 1 on FAIL).
"""
import sys
import tempfile

import torch
from datasets import Dataset
from peft import LoraConfig, get_peft_model
from transformers import AutoTokenizer, LlamaConfig, LlamaForCausalLM
from trl import SFTConfig, SFTTrainer

from finetune_qlora import LowMemSFTTrainer, format_for_training, load_training_data

TOKENIZER = "unsloth/Llama-3.2-3B-Instruct"


def main():
    torch.manual_seed(0)
    tok = AutoTokenizer.from_pretrained(TOKENIZER)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    examples = load_training_data("method_nolabels")[:4]
    prompts, completions = format_for_training(examples, tok, "llama3")
    data = Dataset.from_dict({"prompt": prompts, "completion": completions})

    cfg = LlamaConfig(vocab_size=len(tok), hidden_size=64, intermediate_size=128, num_hidden_layers=2,
                      num_attention_heads=4, num_key_value_heads=2, max_position_embeddings=4096,
                      tie_word_embeddings=True, bos_token_id=tok.bos_token_id, eos_token_id=tok.eos_token_id)
    model = LlamaForCausalLM(cfg)
    model = get_peft_model(model, LoraConfig(
        r=16, lora_alpha=32, lora_dropout=0.0, bias="none", task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]))
    for n, p in model.named_parameters():          # random LoRA B so gradients are non-trivial
        if "lora_B" in n:
            torch.nn.init.normal_(p, std=0.02)

    with tempfile.TemporaryDirectory() as tmp:
        args = SFTConfig(output_dir=tmp, max_length=2048, completion_only_loss=True,
                         per_device_train_batch_size=2, gradient_accumulation_steps=2,
                         report_to="none", bf16=False, fp16=False, use_cpu=True, seed=0,
                         gradient_checkpointing=True, gradient_checkpointing_kwargs={"use_reentrant": False})
        std = SFTTrainer(model=model, args=args, train_dataset=data, processing_class=tok)
        low = LowMemSFTTrainer(model=model, args=args, train_dataset=data, processing_class=tok)
        batch = next(iter(std.get_train_dataloader()))
        batch = {k: (v.to(model.device) if torch.is_tensor(v) else v) for k, v in batch.items()}
        lab = batch["labels"]
        if "completion_mask" in batch:
            lab = lab.masked_fill(batch["completion_mask"] == 0, -100)
        n_answer = int((lab[:, 1:] != -100).sum())
        n_all = int(batch["attention_mask"].sum()) if "attention_mask" in batch else batch["input_ids"].numel()
        print(f"batch: {n_all} tokens, {n_answer} answer tokens carry the loss ({100 * n_answer / n_all:.0f}%)")
        if not 0 < n_answer < 0.9 * n_all:
            print("FAIL: answer-only masking looks wrong")
            sys.exit(1)

        results = []
        for name, trainer in [("standard", std), ("low-mem", low)]:
            model.train()
            model.zero_grad(set_to_none=True)
            loss = trainer.compute_loss(model, dict(batch), num_items_in_batch=torch.tensor(n_answer))
            loss.backward()
            grads = {n: p.grad.detach().clone() for n, p in model.named_parameters() if p.grad is not None}
            results.append((float(loss), grads))
            print(f"{name:>9} loss = {float(loss):.6f}   ({len(grads)} LoRA tensors with gradients)")

    (l1, g1), (l2, g2) = results
    loss_ok = abs(l1 - l2) <= 1e-5 * max(1.0, abs(l1))
    worst = max(float((g1[k] - g2[k]).abs().max() / (g1[k].abs().max() + 1e-12)) for k in g1)
    grad_ok = set(g1) == set(g2) and worst < 1e-4
    print(f"loss difference {abs(l1 - l2):.2e}; worst relative gradient difference {worst:.2e}")
    if loss_ok and grad_ok:
        print("PASS: low-memory mode computes the same loss and gradients as the standard trainer.")
    else:
        print("FAIL: do not start the Llama-3B run; send this output.")
        sys.exit(1)


if __name__ == "__main__":
    main()
