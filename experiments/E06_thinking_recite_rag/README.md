# E06_thinking_recite_rag

**What it tested:** Thinking vs RAG vs recitation (untrained Qwen3-1.7B, thinking on/off), plus extra thinking closed-book seeds 7, 13 and RAG-1/5 at seed 42.

**Command / scripts:** run_think_recite.py (see its header for --probe / --phase options); analysis_t14.py

**Wall time:** Thinking closed 1.47 h and RAG-3 1.66 h for 210 questions (T14 section 5, seed 42).

**Rows and errors (counted from the raw CSVs copied here):**

* `raw/eval_think_extra_seed13.csv`: 210 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/eval_think_extra_seed42.csv`: 420 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/eval_think_extra_seed7.csv`: 210 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/eval_think_recite_seed42.csv`: 840 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/recitation_audit.csv`: 210 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/recitations_seed42.csv`: 210 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/think_probe2.csv`: 14 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids

Folders: `raw/` original model outputs, `annotated/` graded copies (the evidence, from `results_v2/`), `labels/` label sheets, label dictionaries, judgement calls and notes, `logs/` run logs and timing files, `scripts/` the run script(s) used.
Scripts expect to be run from the original `ncert_pilot/` layout (see the top-level README).