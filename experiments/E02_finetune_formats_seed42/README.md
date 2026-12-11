# E02_finetune_formats_seed42

**What it tested:** Fine-tuning formats, seed 42 (Base, Plain SFT, RAFT, CoN, Trust-Align, No-labels, Ours; Ours 3-epoch), 7 retrieval conditions each.

**Command / scripts:** finetune_qlora.py, merge_and_export.py, fix_modelfiles.py, run_remaining.py, run_pilot.py. See README.txt in 07_logs_audits/original_root_docs.

**Wall time:** Training 5.0-6.7 h per model (paper); evaluation wall time not recorded here.

**Rows and errors (counted from the raw CSVs copied here):**

* `raw/eval_v2.csv`: 2436 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/eval_v2_1ep.csv`: 1218 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/eval_v2_baselines.csv`: 6090 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids

Folders: `raw/` original model outputs, `annotated/` graded copies (the evidence, from `results_v2/`), `labels/` label sheets, label dictionaries, judgement calls and notes, `logs/` run logs and timing files, `scripts/` the run script(s) used.
Scripts expect to be run from the original `ncert_pilot/` layout (see the top-level README).