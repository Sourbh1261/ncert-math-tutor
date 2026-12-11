# E12_budget_forcing

**What it tested:** Forced answer budgets: closed book, thinking, seed 42, thinking cap 1,024 / 2,048 / 4,096, num_ctx 10,240; each budget is a separate sampled run.

**Command / scripts:** python run_revision.py --phase forcing --budgets 1024 2048 4096 (chain_part2.sh)

**Wall time:** 630 rows, 0 errors, 3 h 47 min 39 s.

**Rows and errors (counted from the raw CSVs copied here):**

* `raw/eval_rev_forcing.csv`: 630 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids

Folders: `raw/` original model outputs, `annotated/` graded copies (the evidence, from `results_v2/`), `labels/` label sheets, label dictionaries, judgement calls and notes, `logs/` run logs and timing files, `scripts/` the run script(s) used.
Scripts expect to be run from the original `ncert_pilot/` layout (see the top-level README).