# E14_clean_index

**What it tested:** Clean-index check: RAG-3 without thinking, sampled (7,168 tokens), seeds 42, 7, 13, on an index that keeps root signs and pi (721 chunks).

**Command / scripts:** python run_revision.py --phase budget --modes nothink_sampled_7168 --conditions rag_k3 --seeds 42 7 13 --db chroma_db_clean --expect-chunks 721 --out eval_rev_clean_index_rag3.csv

**Wall time:** 630 rows, 0 errors, 1 h 26 min 10 s (01:08:36-02:34:46 on 2026-11-30).

**Rows and errors (counted from the raw CSVs copied here):**

* `raw/eval_rev_clean_index_rag3.csv`: 630 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids

Folders: `raw/` original model outputs, `annotated/` graded copies (the evidence, from `results_v2/`), `labels/` label sheets, label dictionaries, judgement calls and notes, `logs/` run logs and timing files, `scripts/` the run script(s) used.
Scripts expect to be run from the original `ncert_pilot/` layout (see the top-level README).