# E07_robustness_sampling_and_0p6b

**What it tested:** Robustness of the thinking result: (A) thinking RAG-3 seeds 7 and 13, (B) non-thinking with sampling (temp 0.6), (C) Qwen3-0.6B no-think and think.

**Command / scripts:** run_robustness.py --exp A/B/C (see its header); analysis_t15.py

**Wall time:** Not recorded here (robust_log_*.txt have per-answer times).

**Rows and errors (counted from the raw CSVs copied here):**

* `raw/eval_nothink_temp06_seed42.csv`: 420 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/eval_qwen3_06b.csv`: 840 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/eval_think_rag3_seed13.csv`: 210 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/eval_think_rag3_seed7.csv`: 210 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids

Folders: `raw/` original model outputs, `annotated/` graded copies (the evidence, from `results_v2/`), `labels/` label sheets, label dictionaries, judgement calls and notes, `logs/` run logs and timing files, `scripts/` the run script(s) used.
Scripts expect to be run from the original `ncert_pilot/` layout (see the top-level README).