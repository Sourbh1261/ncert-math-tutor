"""
Run the rest of the experiment unattended, one step after another:
  1. train  con, trust_align, method_nolabels, plain_sft   (1 epoch each)
  2. export + register in Ollama  raft, con, trust_align, method_nolabels, plain_sft
  3. evaluate those 5 models on the benchmark -> eval_v2_baselines.csv

Safe to re-run: any adapter that already exists is not retrained, any model already
exported is not re-exported, and run_pilot.py skips results already in the CSV.
Stops at the first error so nothing runs on a broken step.

Usage (from ncert_pilot/, Ollama running):
    python run_remaining.py
"""
import os
import subprocess
import sys
import time

TRAIN = ["con", "trust_align", "method_nolabels", "plain_sft"]
EXPORT = ["raft", "con", "trust_align", "method_nolabels", "plain_sft"]
BENCH = os.path.join("benchmark", "benchmark_ch1_14_210q_experiment_FINAL_V5.csv")
OUT = "eval_v2_baselines.csv"
PY = sys.executable


def run(cmd, label):
    print(f"\n{'=' * 70}\n{time.strftime('%d-%m %H:%M')}  {label}\n  {' '.join(cmd)}\n{'=' * 70}", flush=True)
    t = time.time()
    r = subprocess.run(cmd)
    if r.returncode != 0:
        print(f"\nFAILED: {label} (exit code {r.returncode}). Stopping here.")
        sys.exit(1)
    print(f"done in {(time.time() - t) / 3600:.2f} h", flush=True)


def ollama_name(style):
    return "qwen3-ncert-" + style.replace("_", "-")


def main():
    # 1. training
    for s in TRAIN:
        if os.path.exists(os.path.join("adapters", f"qwen3_1.7b_{s}", "adapter_model.safetensors")):
            print(f"skip training {s}: adapter already exists")
            continue
        run([PY, "finetune_qlora.py", "--style", s, "--epochs", "1"], f"TRAIN {s}")

    # 2. export + register
    for s in EXPORT:
        gguf = os.path.join("gguf_models", f"qwen3_1.7b_{s}.gguf")
        adapter = os.path.join("adapters", f"qwen3_1.7b_{s}", "adapter_model.safetensors")
        fresh = os.path.exists(gguf) and os.path.getmtime(gguf) > os.path.getmtime(adapter)
        if not fresh:
            run([PY, "merge_and_export.py", "--style", s], f"EXPORT {s}")
        run(["ollama", "create", ollama_name(s), "-f", f"Modelfile_{s}"], f"REGISTER {ollama_name(s)}")

    # 3. evaluation
    models = ",".join(ollama_name(s) for s in EXPORT)
    run([PY, "run_pilot.py", "--benchmark", BENCH, "--models", models, "--out", OUT], "EVALUATE 5 models")
    print(f"\nALL DONE. Upload {OUT}.")


if __name__ == "__main__":
    main()
