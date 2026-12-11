# E03_training_seeds_7_13

**What it tested:** Training seeds 7 and 13 (Ours, No-labels, Plain SFT).

**Command / scripts:** run_seed.py, run_seed2.py

**Wall time:** Not recorded here.

**Rows and errors (counted from the raw CSVs copied here):**

* `raw/eval_v2_seed13.csv`: 2436 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/eval_v2_seed13_plainsft.csv`: 1218 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/eval_v2_seed7.csv`: 2436 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/eval_v2_seed7_plainsft.csv`: 1218 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids

Folders: `raw/` original model outputs, `annotated/` graded copies (the evidence, from `results_v2/`), `labels/` label sheets, label dictionaries, judgement calls and notes, `logs/` run logs and timing files, `scripts/` the run script(s) used.
Scripts expect to be run from the original `ncert_pilot/` layout (see the top-level README).