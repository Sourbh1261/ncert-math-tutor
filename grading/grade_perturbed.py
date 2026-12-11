"""Grade the perturbed run with the same tool and rules as every other run.
  python grade_perturbed.py list  eval_perturbed_seed42.csv   -> to_label_eval_perturbed_seed42.csv (fill 'label': c/p/i)
  python grade_perturbed.py apply eval_perturbed_seed42.csv   -> eval_perturbed_seed42_annotated.csv
"""
import os
import grade_new

grade_new.BENCH = os.path.join("benchmark", "benchmark_perturbed_v1.csv")
grade_new.main()
