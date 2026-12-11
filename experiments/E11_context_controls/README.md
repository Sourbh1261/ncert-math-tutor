# E11_context_controls

**What it tested:** Context controls: oracle, distractor, oracle+distractor, one random chunk, three random chunks, neutral-prompt RAG-3; seed 42 (both modes), then seeds 7 and 13 (random-3 and neutral RAG-3). The no-thinking rows here are GREEDY, not sampled.

**Command / scripts:** python run_revision.py --phase context; python run_revision.py --phase context --seeds 7 13 --conditions random_irrelevant_3 rag_k3_neutral (chain_part2.sh)

**Wall time:** Seed 42: 1,638 rows, 0 errors, 8 h 25 min. Seeds 7/13: 1,680 rows, 0 errors, 7 h 56 min 50 s, 1 ctx_overflow row.

**Rows and errors (counted from the raw CSVs copied here):**

* `raw/eval_rev_context.csv`: 1638 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/eval_rev_context_s7_13.csv`: 1680 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids

Folders: `raw/` original model outputs, `annotated/` graded copies (the evidence, from `results_v2/`), `labels/` label sheets, label dictionaries, judgement calls and notes, `logs/` run logs and timing files, `scripts/` the run script(s) used.
Scripts expect to be run from the original `ncert_pilot/` layout (see the top-level README).