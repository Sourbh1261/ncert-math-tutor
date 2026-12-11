# E01_phase1_diagnostic

**What it tested:** Phase 1 diagnostic: untrained Qwen3-1.7B, 1,218 runs, oracle audit and repair.

**Command / scripts:** run_pilot.py; analyze_pilot.py

**Wall time:** Original wall time not recorded in the files copied here.

**Rows and errors (counted from the raw CSVs copied here):**

* `raw/old_results/pilot_results.csv`: 35 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/old_results/pilot_results_old.csv`: 35 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/old_results/pilot_results_raw_5q.csv`: 35 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/results/qwen3_1.7b/analysis/results_qwen3_1.7b_ANNOTATED_V3.csv`: 1218 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/results/qwen3_1.7b/analysis/results_qwen3_1.7b_full_ANALYSIS_V7.csv`: 1218 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/results/qwen3_1.7b/oracle_repair_V4/qwen3_1.7b_oracle_repair_smoke10_V4_results.csv`: 20 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/results/qwen3_1.7b/oracle_repair_V4/inputs/qwen3_1.7b_oracle_repair_benchmark_V4.csv`: 155 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/results/qwen3_1.7b/oracle_repair_V4/inputs/qwen3_1.7b_oracle_repair_smoke10_V4.csv`: 10 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/results/qwen3_1.7b/oracle_repair_V4/provenance/qwen3_1.7b_oracle_repair_expected_runs_V4.csv`: 214 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/results/qwen3_1.7b/oracle_repair_V4/provenance/qwen3_1.7b_oracle_repair_source_audit_V4.csv`: 155 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/results/qwen3_1.7b/oracle_repair_V4/provenance/qwen3_1.7b_oracle_repair_unresolved_V4.csv`: 1 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/results/qwen3_1.7b/oracle_repair_V4/raw/qwen3_1.7b_oracle_repair_V4_raw.csv`: 214 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/results/qwen3_1.7b/oracle_repair_V4/raw/qwen3_1.7b_oracle_repair_smoke10_V4_results_MANUALLY_ANNOTATED.csv`: 20 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/results/qwen3_1.7b/processed/results_qwen3_1.7b_full_CLEANED_V6.csv`: 1218 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/results/qwen3_1.7b/raw/results_qwen3_1.7b_full_RAW.csv`: 1218 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids
* `raw/results/qwen3_1.7b/validation/sanity_results_14q.csv`: 98 rows, 0 rows with an [ERROR] response, 0 duplicate run_ids

Folders: `raw/` original model outputs, `annotated/` graded copies (the evidence, from `results_v2/`), `labels/` label sheets, label dictionaries, judgement calls and notes, `logs/` run logs and timing files, `scripts/` the run script(s) used.
Scripts expect to be run from the original `ncert_pilot/` layout (see the top-level README).