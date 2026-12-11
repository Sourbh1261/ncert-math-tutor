# E09_greedy_repeat

**What it tested:** Greedy repeat of the stored greedy baseline (A'), closed book and RAG-3.

**Command / scripts:** python run_revision.py --phase greedy_repeat  -> eval_rev_greedy_repeat.csv

**Wall time:** 420 rows, 0 errors, 22:00:02-22:49:13 on 2026-11-28 (49 min 11 s).

**Rows and errors (counted from the raw CSVs copied here):**

* `raw/eval_rev_greedy_repeat.csv`: 420 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids

Folders: `raw/` original model outputs, `annotated/` graded copies (the evidence, from `results_v2/`), `labels/` label sheets, label dictionaries, judgement calls and notes, `logs/` run logs and timing files, `scripts/` the run script(s) used.
Scripts expect to be run from the original `ncert_pilot/` layout (see the top-level README).