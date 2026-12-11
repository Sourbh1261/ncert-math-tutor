"""
Second base model: repeat the key comparison on Llama 3.2 (a different model family).

Trains Plain SFT (no passages) and No-labels (passages) with the SAME training data and
settings as Qwen (QLoRA r16, 1 epoch, bf16, max length 2048), exports them plus the
untrained model to GGUF, registers them in Ollama and runs the same 210-question benchmark.
Your Qwen models, adapters, GGUF files and Modelfiles are not touched.

Prompt format: Llama 3 chat format with NO system block, identical in training and in the
Ollama Modelfile (see finetune_qlora.py / merge_and_export.py).

3B on a 4 GB GPU (applies to all three 3B models alike, so the comparison stays fair):
  - served as q4_K_M (exported as f16, quantized by Ollama) so it fits in GPU memory;
    q8_0 does not fit and runs ~5x slower,
  - trained with --low-mem (same loss; checked by test_lowmem.py before training starts),
  - large temporary files go to %USERPROFILE%/ncert_llama_tmp (outside OneDrive) and are
    deleted after each model is registered.

Usage (from ncert_pilot/, Ollama running):
    python run_llama.py --size 3b            # full run, seed 42 (also evaluates the untrained model)
    python run_llama.py --size 3b --seed 7   # optional second seed
    python run_llama.py --probe --size 1b    # untrained model only, closed book (already done)
Outputs: eval_llama_3b_seed42.csv, ...
Safe to re-run: finished steps are skipped.
"""
import argparse
import os
import shutil
import subprocess
import sys
import time

STYLES = ["plain_sft", "method_nolabels"]
BENCH = os.path.join("benchmark", "benchmark_ch1_14_210q_experiment_FINAL_V5.csv")
PY = sys.executable

ap = argparse.ArgumentParser()
ap.add_argument("--seed", type=int, default=42)
ap.add_argument("--size", choices=["1b", "3b"], default="3b")
ap.add_argument("--probe", action="store_true", help="only the untrained model, closed book, all questions")
args = ap.parse_args()
SEED, SIZE = args.seed, args.size
# ungated copies of meta-llama/Llama-3.2-{1B,3B}-Instruct (identical weights)
HF_MODEL = {"1b": "unsloth/Llama-3.2-1B-Instruct", "3b": "unsloth/Llama-3.2-3B-Instruct"}[SIZE]
TAG = f"llama3.2_{SIZE}"
PREFIX = f"llama32-{SIZE}-ncert"
QUANT = "q4_K_M" if SIZE == "3b" else None         # None = q8_0 straight from the converter
LOW_MEM = SIZE == "3b"
SUF = "" if SEED == 42 else f"-s{SEED}"
ADAPTERS = f"adapters_llama_{SIZE}" + ("" if SEED == 42 else f"_seed{SEED}")
TMP = os.path.join(os.path.expanduser("~"), "ncert_llama_tmp") if QUANT else "."
MERGED = os.path.join(TMP, "merged_llama")
GGUF = os.path.join(TMP, f"gguf_llama_{SIZE}" + ("_f16" if QUANT else "") + ("" if SEED == 42 else f"_seed{SEED}"))
BASE_GGUF = os.path.join(TMP, f"gguf_llama_{SIZE}" + ("_f16" if QUANT else ""))
MARKERS = f"registered_llama_{SIZE}"


def run(cmd, label):
    print(f"\n{'=' * 70}\n{time.strftime('%d-%m %H:%M')}  {label}\n  {' '.join(cmd)}\n{'=' * 70}", flush=True)
    t = time.time()
    if subprocess.run(cmd).returncode != 0:
        print(f"\nFAILED: {label}. Stopping here. Copy the error above and send it.")
        sys.exit(1)
    print(f"done in {(time.time() - t) / 3600:.2f} h", flush=True)


def build(style, gguf_dir, name):
    """Merge (or plain copy, for base) -> GGUF -> Modelfile -> ollama create. Skipped if done."""
    os.makedirs(MARKERS, exist_ok=True)
    marker = os.path.join(MARKERS, f"{name}.{QUANT or 'q8_0'}")
    if os.path.exists(marker):
        print(f"{name} already registered ({QUANT or 'q8_0'}), skipping export.")
        return
    gguf = os.path.join(gguf_dir, f"{TAG}_{style}.gguf")
    mf = f"Modelfile_llama_{SIZE}_{style}" + ("" if style == "base" or SEED == 42 else f"_seed{SEED}")
    if not os.path.exists(gguf) or not os.path.exists(mf):
        os.makedirs(gguf_dir, exist_ok=True)
        run([PY, "merge_and_export.py", "--style", style, "--base-model", HF_MODEL, "--tag", TAG,
             "--adapter-dir", ADAPTERS, "--output-dir", MERGED, "--gguf-dir", gguf_dir,
             "--outtype", "f16" if QUANT else "q8_0"],
            f"EXPORT {TAG} {style}" + ("" if style == "base" else f" (seed {SEED})"))
        os.replace(f"Modelfile_{TAG}_{style}", mf)
        shutil.rmtree(os.path.join(MERGED, f"{TAG}_{style}"), ignore_errors=True)
    cmd = ["ollama", "create", name, "-f", mf] + (["--quantize", QUANT] if QUANT else [])
    run(cmd, f"REGISTER {name}" + (f" ({QUANT})" if QUANT else ""))
    if QUANT:
        os.remove(gguf)   # the f16 file (6+ GB) is no longer needed: Ollama keeps its own copy
    open(marker, "w").write(name)


def main():
    base = f"{PREFIX}-base"
    build("base", BASE_GGUF, base)

    if args.probe:
        out = f"llama_{SIZE}_probe.csv"
        run([PY, "run_pilot.py", "--benchmark", BENCH, "--models", base,
             "--conditions", "closed_book", "--out", out], "PROBE (closed book, 210 questions)")
        print(f"\nPROBE DONE. Upload {out}.")
        return

    models = []
    for s in STYLES:
        adapter = os.path.join(ADAPTERS, f"{TAG}_{s}", "adapter_model.safetensors")
        if not os.path.exists(adapter):
            if LOW_MEM and not os.path.exists("lowmem_test_passed.txt"):
                run([PY, "test_lowmem.py"], "SELF-TEST of the low-memory training mode")
                open("lowmem_test_passed.txt", "w").write("ok")
            run([PY, "finetune_qlora.py", "--style", s, "--model", HF_MODEL, "--tag", TAG,
                 "--epochs", "1", "--seed", str(SEED), "--output-dir", ADAPTERS]
                + (["--low-mem"] if LOW_MEM else []),
                f"TRAIN {TAG} {s} (seed {SEED})")
        name = f"{PREFIX}-" + s.replace("_", "-") + SUF
        build(s, GGUF, name)
        models.append(name)

    if SEED == 42:
        models = [base] + models
    out = f"eval_llama_{SIZE}_seed{SEED}.csv"
    run([PY, "run_pilot.py", "--benchmark", BENCH, "--models", ",".join(models), "--out", out], "EVALUATE")
    print(f"\nALL DONE. Upload {out}.")


if __name__ == "__main__":
    main()
