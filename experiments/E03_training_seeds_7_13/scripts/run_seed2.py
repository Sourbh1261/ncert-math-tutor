"""
Test 1: second training seed for Ours (method_grounded) and No-labels (method_nolabels).

Trains both again with --seed 7, exports them, registers them in Ollama under NEW names
(qwen3-ncert-method-grounded-s7, qwen3-ncert-method-nolabels-s7) and evaluates them.
Your seed-42 models, adapters, GGUF files and Modelfiles are not touched.

Safe to re-run: finished steps are skipped.

Usage (from ncert_pilot/, Ollama running):
    python run_seed2.py
Output: eval_v2_seed7.csv
"""
import os
import shutil
import subprocess
import sys
import time

SEED = 7
STYLES = ["method_grounded", "method_nolabels"]
ADAPTERS, MERGED, GGUF = f"adapters_seed{SEED}", f"merged_seed{SEED}", f"gguf_seed{SEED}"
BENCH = os.path.join("benchmark", "benchmark_ch1_14_210q_experiment_FINAL_V5.csv")
OUT = f"eval_v2_seed{SEED}.csv"
PY = sys.executable


def run(cmd, label):
    print(f"\n{'=' * 70}\n{time.strftime('%d-%m %H:%M')}  {label}\n  {' '.join(cmd)}\n{'=' * 70}", flush=True)
    t = time.time()
    if subprocess.run(cmd).returncode != 0:
        print(f"\nFAILED: {label}. Stopping here.")
        sys.exit(1)
    print(f"done in {(time.time() - t) / 3600:.2f} h", flush=True)


def name(style):
    return "qwen3-ncert-" + style.replace("_", "-") + f"-s{SEED}"


def main():
    for s in STYLES:
        adapter = os.path.join(ADAPTERS, f"qwen3_1.7b_{s}", "adapter_model.safetensors")
        if not os.path.exists(adapter):
            run([PY, "finetune_qlora.py", "--style", s, "--epochs", "1", "--seed", str(SEED),
                 "--output-dir", ADAPTERS], f"TRAIN {s} (seed {SEED})")

        gguf = os.path.join(GGUF, f"qwen3_1.7b_{s}.gguf")
        modelfile = f"Modelfile_{s}"
        backup = modelfile + ".seed42.bak"
        if not os.path.exists(gguf):
            if os.path.exists(modelfile):
                shutil.copy(modelfile, backup)           # keep the seed-42 Modelfile safe
            os.makedirs(GGUF, exist_ok=True)
            run([PY, "merge_and_export.py", "--style", s, "--adapter-dir", ADAPTERS,
                 "--output-dir", MERGED, "--gguf-dir", GGUF], f"EXPORT {s} (seed {SEED})")
            shutil.move(modelfile, f"Modelfile_{s}_seed{SEED}")
            if os.path.exists(backup):
                shutil.move(backup, modelfile)
        run(["ollama", "create", name(s), "-f", f"Modelfile_{s}_seed{SEED}"], f"REGISTER {name(s)}")

    models = ",".join(name(s) for s in STYLES)
    run([PY, "run_pilot.py", "--benchmark", BENCH, "--models", models, "--out", OUT], "EVALUATE")
    print(f"\nALL DONE. Upload {OUT}.")


if __name__ == "__main__":
    main()
