# E08_perturbed_numbers

**What it tested:** Contamination control: 67 number-perturbed questions under the four main conditions (no thinking / thinking, closed / RAG-3).

**Command / scripts:** run_perturbed.py; grade_perturbed.py; analysis_perturbed.py

**Wall time:** Not recorded here.

**Rows and errors (counted from the raw CSVs copied here):**

* `raw/eval_perturbed_seed42.csv`: 268 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids

Folders: `raw/` original model outputs, `annotated/` graded copies (the evidence, from `results_v2/`), `labels/` label sheets, label dictionaries, judgement calls and notes, `logs/` run logs and timing files, `scripts/` the run script(s) used.
Scripts expect to be run from the original `ncert_pilot/` layout (see the top-level README).