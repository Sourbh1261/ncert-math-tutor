# E13_sampled_nothink_context

**What it tested:** Sampled no-thinking (7,168 tokens) with three random chunks and neutral RAG-3, seeds 42, 7, 13.

**Command / scripts:** followup_part3.sh (STAGES=CTX) -> run_revision_sampled_ctx.py --seeds 42 7 13

**Wall time:** 1,260 rows, 0 errors, 2 h 40 min 43 s (21:39:47-00:20:30).

**Rows and errors (counted from the raw CSVs copied here):**

* `raw/eval_rev_context_sampled_nothink.csv`: 1260 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids

Folders: `raw/` original model outputs, `annotated/` graded copies (the evidence, from `results_v2/`), `labels/` label sheets, label dictionaries, judgement calls and notes, `logs/` run logs and timing files, `scripts/` the run script(s) used.
Scripts expect to be run from the original `ncert_pilot/` layout (see the top-level README).