"""
Phase 4B: Merge LoRA adapter into base model and convert to GGUF for Ollama.

Usage (run once per style):
    python merge_and_export.py --style method_grounded
    python merge_and_export.py --style raft
    python merge_and_export.py --style con
    python merge_and_export.py --style trust_align

This script:
  1. Loads Qwen3-1.7B base model (in CPU/RAM — no GPU needed)
  2. Merges the LoRA adapter weights into the base model
  3. Saves the merged model in HuggingFace format
  4. Converts to GGUF Q4_K_M via llama.cpp (auto-cloned if missing)
  5. Creates an Ollama Modelfile
  6. Prints the 'ollama create' command to register it

Requirements:
  - ~8 GB free RAM (merges in float16 on CPU)
  - git (for cloning llama.cpp if not present)
"""

import argparse
import os
import shutil
import subprocess
import sys
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

VALID_STYLES = ["raft", "con", "trust_align", "method_grounded", "plain_sft", "method_nolabels"]
MODEL_NAME = "Qwen/Qwen3-1.7B"
LLAMA_CPP_DIR = "llama.cpp"


def merge_adapter(base_model_name, adapter_dir, merged_dir):
    """adapter_dir=None exports the untrained base model through the same path."""
    """Load base model + LoRA adapter, merge, and save."""
    print(f"\n── Step 1: Merging LoRA adapter ──")
    print(f"Base model: {base_model_name}")
    print(f"Adapter: {adapter_dir}")
    print(f"Output: {merged_dir}")

    # Load base model in fp16 on CPU (uses ~3.4 GB RAM for 1.7B params)
    print("Loading base model (fp16, CPU)...")
    base_model = AutoModelForCausalLM.from_pretrained(
        base_model_name,
        dtype=torch.float16,
        device_map="cpu",
        trust_remote_code=True,
    )

    print("Loading tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained(base_model_name, trust_remote_code=True)

    if adapter_dir is None:
        model = base_model
    else:
        print("Loading LoRA adapter...")
        model = PeftModel.from_pretrained(base_model, adapter_dir)
        print("Merging weights...")
        model = model.merge_and_unload()

    print(f"Saving merged model to {merged_dir}...")
    os.makedirs(merged_dir, exist_ok=True)
    model.save_pretrained(merged_dir, safe_serialization=True)
    tokenizer.save_pretrained(merged_dir)

    print(f"Merged model saved. Size: {sum(f.stat().st_size for f in __import__('pathlib').Path(merged_dir).rglob('*') if f.is_file()) / 1e9:.2f} GB")
    return merged_dir


def ensure_llama_cpp():
    """Clone llama.cpp if not present, return path to convert script."""
    convert_script = os.path.join(LLAMA_CPP_DIR, "convert_hf_to_gguf.py")

    if os.path.exists(convert_script):
        print(f"llama.cpp already present at {LLAMA_CPP_DIR}")
    else:
        print(f"Cloning llama.cpp...")
        subprocess.run(
            ["git", "clone", "--depth", "1",
             "https://github.com/ggml-org/llama.cpp.git", LLAMA_CPP_DIR],
            check=True
        )

    # Do NOT pip-install llama.cpp's requirements.txt here: it downgrades torch and
    # transformers and breaks fine-tuning. Its packages were installed in the first run.
    try:
        import gguf  # noqa: F401  (the one package the converter really needs)
    except ImportError:
        print("Installing the 'gguf' package (needed for conversion)...")
        subprocess.run([sys.executable, "-m", "pip", "install", "gguf", "-q"], check=False)

    return convert_script


def convert_to_gguf(merged_dir, gguf_path, convert_script, outtype="q8_0"):
    """Convert HuggingFace model to GGUF format."""
    print(f"\n── Step 2: Converting to GGUF ──")
    print(f"Input: {merged_dir}")
    print(f"Output: {gguf_path}")

    cmd = [
        sys.executable, convert_script,
        merged_dir,
        "--outfile", gguf_path,
        "--outtype", outtype,  # q8_0 (default); f16 when Ollama quantizes afterwards
    ]

    print(f"Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print(f"GGUF conversion failed!")
        print(f"STDOUT: {result.stdout[-2000:]}")
        print(f"STDERR: {result.stderr[-2000:]}")
        # Try without quantization (output as f16, then quantize with Ollama)
        print("\nRetrying with f16 output...")
        cmd[-1] = "f16"
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"f16 conversion also failed!")
            print(f"STDERR: {result.stderr[-2000:]}")
            sys.exit(1)

    size_gb = os.path.getsize(gguf_path) / 1e9
    print(f"GGUF file created: {gguf_path} ({size_gb:.2f} GB)")
    return gguf_path


LLAMA3_MODELFILE = """FROM {gguf}

PARAMETER temperature 0
PARAMETER seed 42
PARAMETER num_ctx 8192
PARAMETER num_predict 1024
PARAMETER stop "<|eot_id|>"
PARAMETER stop "<|start_header_id|>"

TEMPLATE \"\"\"<|start_header_id|>user<|end_header_id|>

{{{{ .Prompt }}}}<|eot_id|><|start_header_id|>assistant<|end_header_id|>

\"\"\"
"""


GEMMA3_MODELFILE = """FROM {gguf}

PARAMETER temperature 0
PARAMETER seed 42
PARAMETER num_ctx 8192
PARAMETER num_predict 1024
PARAMETER stop "<end_of_turn>"
PARAMETER stop "<start_of_turn>"

TEMPLATE \"\"\"<start_of_turn>user
{{{{ .Prompt }}}}<end_of_turn>
<start_of_turn>model
\"\"\"
"""
MODELFILES = {"llama3": LLAMA3_MODELFILE, "gemma3": GEMMA3_MODELFILE}


def create_modelfile(style, gguf_path, modelfile_path, template="qwen3"):
    """Create an Ollama Modelfile. IDENTICAL for every model (same as fix_modelfiles.py):
    no system prompt and an empty think block, exactly matching the training format,
    so the only difference between models is the fine-tuned weights."""
    print(f"\n── Step 3: Creating Ollama Modelfile ──")
    abs_gguf = os.path.abspath(gguf_path)
    if template in MODELFILES:
        with open(modelfile_path, "w", encoding="utf-8") as f:
            f.write(MODELFILES[template].format(gguf=abs_gguf))
        print(f"Modelfile saved: {modelfile_path} ({template} format, no system prompt)")
        return modelfile_path
    content = f"""FROM {abs_gguf}

PARAMETER temperature 0
PARAMETER seed 42
PARAMETER num_ctx 8192
PARAMETER num_predict 1024
PARAMETER stop "<|im_end|>"
PARAMETER stop "<|im_start|>"

TEMPLATE \"\"\"<|im_start|>user
{{{{ .Prompt }}}}<|im_end|>
<|im_start|>assistant
<think>

</think>

\"\"\"
"""
    with open(modelfile_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Modelfile saved: {modelfile_path}")
    return modelfile_path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--style", required=True, choices=VALID_STYLES + ["base"],
                        help="'base' exports the untrained model (no adapter)")
    parser.add_argument("--tag", default="qwen3_1.7b", help="name prefix of adapter/merged/gguf files")
    parser.add_argument("--outtype", default="q8_0", choices=["q8_0", "f16"],
                        help="GGUF type written by the converter (f16 if Ollama quantizes later)")
    parser.add_argument("--base-model", default=MODEL_NAME)
    parser.add_argument("--adapter-dir", default="adapters")
    parser.add_argument("--output-dir", default="merged_models")
    parser.add_argument("--gguf-dir", default="gguf_models")
    parser.add_argument("--skip-merge", action="store_true",
                        help="Skip merge step (already done)")
    parser.add_argument("--skip-convert", action="store_true",
                        help="Skip GGUF conversion (already done)")
    args = parser.parse_args()

    style = args.style
    bm = args.base_model.lower()
    template = "llama3" if "llama" in bm else "gemma3" if "gemma" in bm else "qwen3"
    adapter_path = None if style == "base" else os.path.join(args.adapter_dir, f"{args.tag}_{style}")
    merged_path = os.path.join(args.output_dir, f"{args.tag}_{style}")
    gguf_path = os.path.join(args.gguf_dir, f"{args.tag}_{style}.gguf")
    # Qwen keeps its original Modelfile names; other models get their own, so nothing is overwritten
    modelfile_path = f"Modelfile_{style}" if args.tag == "qwen3_1.7b" else f"Modelfile_{args.tag}_{style}"
    ollama_name = f"qwen3-ncert-{style.replace('_', '-')}"

    print(f"\n{'='*60}")
    print(f"Merge & Export: {style}")
    print(f"{'='*60}")

    # Check adapter exists
    if adapter_path is not None and not os.path.exists(adapter_path):
        print(f"ERROR: Adapter not found at {adapter_path}")
        print(f"Run: python finetune_qlora.py --style {style}")
        sys.exit(1)

    # Step 1: Merge
    if not args.skip_merge:
        merge_adapter(args.base_model, adapter_path, merged_path)
    else:
        print(f"Skipping merge (using existing {merged_path})")

    # Step 2: Convert to GGUF
    if not args.skip_convert:
        os.makedirs(args.gguf_dir, exist_ok=True)
        convert_script = ensure_llama_cpp()
        convert_to_gguf(merged_path, gguf_path, convert_script, args.outtype)
    else:
        print(f"Skipping conversion (using existing {gguf_path})")

    # Step 3: Create Modelfile
    create_modelfile(style, gguf_path, modelfile_path, template)

    # Step 4: Print Ollama import command
    print(f"\n{'='*60}")
    print(f"ALL DONE for {style}!")
    print(f"{'='*60}")
    print(f"\nTo register in Ollama, run:")
    print(f"  ollama create {ollama_name} -f {modelfile_path}")
    print(f"\nTo test:")
    print(f"  ollama run {ollama_name} \"Find the zeroes of x^2 - 3\"")
    print(f"\nModel name for evaluation: {ollama_name}")

    # Optionally clean up the large merged HF model to save disk
    print(f"\nTip: After 'ollama create' succeeds, you can delete the")
    print(f"merged HF model to save ~3.4 GB disk space:")
    print(f"  rmdir /s /q {merged_path}")


if __name__ == "__main__":
    main()
