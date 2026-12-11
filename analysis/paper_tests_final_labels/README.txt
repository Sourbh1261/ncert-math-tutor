Paper tables T0-T16 recomputed on the FINAL labels (known_all.json), without touching paper_tests/ or results_v2/.
Method (2026-11-30): copy results_v2/*_annotated.csv to a scratch folder, set correctness_manual from known_all.json via
(question_id, grade_new.key_of(row)) (rows not found keep the stored label: only the two Llama probe files, not used in the paper),
copy paper_analyses.py, analysis_t14.py, analysis_t15.py, analysis_perturbed.py, analysis_greedy_repeat.py next to them and run:
  python paper_analyses.py ; python analysis_t14.py results_v2/eval_think_extra_seed42_annotated.csv results_v2/eval_think_extra_seed7_annotated.csv results_v2/eval_think_extra_seed13_annotated.csv ;
  python analysis_t15.py ; python analysis_perturbed.py ; python analysis_greedy_repeat.py
paper_extra_numbers_stored_vs_final.txt comes from paper_extra_numbers.py (run in the same scratch folder; prints STORED labels first, which reproduce every paper value, then FINAL labels).
62 of 33,222 stored labels differ from the final labels.
