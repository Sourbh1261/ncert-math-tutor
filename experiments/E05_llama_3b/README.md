# E05_llama_3b

**What it tested:** Second model family: Llama-3.2-3B-Instruct (Base, Plain SFT, No-labels; q4_K_M, low-memory training); includes unused Llama-1B and 3B probes.

**Command / scripts:** run_llama.py, test_lowmem.py

**Wall time:** Not recorded here.

**Rows and errors (counted from the raw CSVs copied here):**

* `raw/eval_llama_3b_seed42.csv`: 3654 rows, 1 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/llama_1b_probe.csv`: 210 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/llama_3b_probe.csv`: 210 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids

Folders: `raw/` original model outputs, `annotated/` graded copies (the evidence, from `results_v2/`), `labels/` label sheets, label dictionaries, judgement calls and notes, `logs/` run logs and timing files, `scripts/` the run script(s) used.
Scripts expect to be run from the original `ncert_pilot/` layout (see the top-level README).