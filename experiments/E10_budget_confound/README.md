# E10_budget_confound

**What it tested:** Budget / sampling confound: sampled no-thinking, seed 42 with 1,024 tokens (B) and 7,168 tokens (C), then C for seeds 7 and 13; closed book and RAG-3.

**Command / scripts:** python run_revision.py --phase budget (seed 42); python run_revision.py --phase budget --modes nothink_sampled_7168 --seeds 7 13 (chain_part2.sh)

**Wall time:** Seed 42: 420 rows, 0 errors, 49 min 42 s. Seeds 7/13: 840 rows, 0 errors, 1 h 42 min 39 s.

**Rows and errors (counted from the raw CSVs copied here):**

* `raw/eval_rev_budget.csv`: 420 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/eval_rev_budget_s7_13.csv`: 840 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids

Folders: `raw/` original model outputs, `annotated/` graded copies (the evidence, from `results_v2/`), `labels/` label sheets, label dictionaries, judgement calls and notes, `logs/` run logs and timing files, `scripts/` the run script(s) used.
Scripts expect to be run from the original `ncert_pilot/` layout (see the top-level README).