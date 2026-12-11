# CH4_Q009 label fix (done 2026-11-29, as instructed)
* `known_all.json` entry 5144 (`C10_MATH_CH4_Q009`, answer `x^2 + x - 528 = 0`) changed c -> i. Backup: `known_all_backup_before_CH4_Q009_fix.json`. The key is `2x^2 + x - 528 = 0`; the same wrong equation was already labelled i in two other forms (entries 9406, 9703).
* Rows affected in all annotated result files: **1 row**, `eval_v2_seed13_plainsft_annotated.csv`, model `qwen3-ncert-plain-sft-s13`, closed book (correct -> incorrect). The annotated CSVs were not edited; `run_phase4_analysis.py` re-labels from `known_all.json` at run time.
* Numbers that moved (statistical_analysis_v1_prefix_CH4_Q009_labels.md -> statistical_analysis_v1_current_labels.md):
  * H4 (No-labels minus Plain SFT retrieval effect, mean of RAG-1/3/5): +7.6 -> +7.4 points; p 0.0012 -> 0.0017; Holm 0.0036 -> 0.0051.
  * H4 restricted to RAG-3: +5.9 -> +5.7; p 0.0364 -> 0.0430 (still below .05, close to the line).
  * H4 with 'Ours' instead of No-labels: +6.9 -> +6.8; p 0.0022 -> 0.0029.
  * H2 two-run variant Holm: 0.0046 -> 0.0051 (the Holm rank changes with H4).
  * H1, H2 (stored), H3: unchanged. Plain SFT seed-13 closed book: one question fewer correct (-0.5 points on that run).
* The chapter sensitivity analysis (`sensitivity_chapters.md`) reads the stored annotations, so it still uses the pre-fix label for that one row; it covers no model other than the Qwen base and Plain/No-labels RAG-3 comparison and the effect is at most 0.5 point on one run.
