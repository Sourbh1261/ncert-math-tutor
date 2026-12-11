"""
Test 1: second training seed for Ours (method_grounded) and No-labels (method_nolabels).

Trains both again with --seed 7, exports them, registers them in Ollama under NEW names
(qwen3-ncert-method-grounded-s7, qwen3-ncert-method-nolabels-s7) and evaluates them.
Your seed-42 models, adapters, GGUF files and Modelfiles are not touched.

Safe to re-run: finished steps are skipped.

Usage (from ncert_pilot/, Ollama running):
    python run_seed.py              # seed 7
    python run_seed.py --seed 13    # any other seed
    python run_seed.py --seed 7 --styles plain_sft    # other styles
    python run_seed.py --seed 42 --styles plain_sft --epochs 4   # step-matched Plain SFT control
Output: eval_v2_seed<N>.csv (default styles) or eval_v2_seed<N>_<styles>.csv
"""
import argparse
import os
import shutil
import subprocess
import sys
import time

_ap = argparse.ArgumentParser()
_ap.add_argument("--seed", type=int, default=7)
_ap.add_argument("--styles", default="method_grounded,method_nolabels")
_ap.add_argument("--epochs", type=int, default=1, help="e.g. 4 for the step-matched Plain SFT control")
_args = _ap.parse_args()
SEED, EPOCHS = _args.seed, _args.epochs
STYLES = [s.strip() for s in _args.styles.split(",") if s.strip()]
EP = "" if EPOCHS == 1 else f"_{EPOCHS}ep"          # keeps 1-epoch files untouched
ADAPTERS, MERGED, GGUF = f"adapters_seed{SEED}{EP}", f"merged_seed{SEED}{EP}", f"gguf_seed{SEED}{EP}"
BENCH = os.path.join("benchmark", "benchmark_ch1_14_210q_experiment_FINAL_V5.csv")
OUT = (f"eval_v2_seed{SEED}.csv" if STYLES == ["method_grounded", "method_nolabels"] and not EP
       else f"eval_v2_seed{SEED}_{'_'.join(s.replace('_', '') for s in STYLES)}{EP}.csv")
PY = sys.executable


def run(cmd, label):
    print(f"\n{'=' * 70}\n{time.strftime('%d-%m %H:%M')}  {label}\n  {' '.join(cmd)}\n{'=' * 70}", flush=True)
    t = time.time()
    if subprocess.run(cmd).returncode != 0:
        print(f"\nFAILED: {label}. Stopping here.")
        sys.exit(1)
    print(f"done in {(time.time() - t) / 3600:.2f} h", flush=True)


def name(style):
    return "qwen3-ncert-" + style.replace("_", "-") + EP.replace("_", "-") + f"-s{SEED}"


def main():
    for s in STYLES:
        adapter = os.path.join(ADAPTERS, f"qwen3_1.7b_{s}", "adapter_model.safetensors")
        if not os.path.exists(adapter):
            run([PY, "finetune_qlora.py", "--style", s, "--epochs", str(EPOCHS), "--seed", str(SEED),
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
            shutil.move(modelfile, f"Modelfile_{s}_seed{SEED}{EP}")
            if os.path.exists(backup):
                shutil.move(backup, modelfile)
        run(["ollama", "create", name(s), "-f", f"Modelfile_{s}_seed{SEED}{EP}"], f"REGISTER {name(s)}")

    models = ",".join(name(s) for s in STYLES)
    run([PY, "run_pilot.py", "--benchmark", BENCH, "--models", models, "--out", OUT], "EVALUATE")
    print(f"\nALL DONE. Upload {OUT}.")


if __name__ == "__main__":
    main()
