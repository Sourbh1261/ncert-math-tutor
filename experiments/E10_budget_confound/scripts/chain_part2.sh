#!/bin/bash
# Part-2 queue: waits for the seed-42 context run, then forcing -> budget s7/13 -> context s7/13. Stops on any failed smoke test.
cd "c:/Users/Sourbh/OneDrive/Desktop/M.tech/Semester 3/Projects/rag/ncert_pilot"
export PYTHONIOENCODING=utf-8; P=/c/Users/Sourbh/anaconda3/envs/rag/python.exe
while [ "$(wc -l < rev_times_context.txt)" -lt 2 ]; do sleep 60; done
stamp(){ echo "$1 $(date +%F' '%T)" >> part2_times.txt; }
smoke_ok(){ $P -I -c "
import csv,sys
r=list(csv.DictReader(open('$1',encoding='utf-8-sig')))
bad=[x for x in r if x['model_response'].startswith('[ERROR]')]
print('$1',len(r),'rows',len(bad),'errors'); sys.exit(1 if bad or not r else 0)"; }
stamp forcing_start
$P run_revision.py --phase forcing --budgets 1024 2048 4096 > rev_log_forcing.txt 2>&1 || { stamp forcing_FAILED; exit 1; }
stamp forcing_end
$P run_revision.py --phase budget --seeds 7 13 --modes nothink_sampled_7168 --limit 3 --out eval_rev_smoke_p2_budget.csv > smoke_log_p2_budget.txt 2>&1 && smoke_ok eval_rev_smoke_p2_budget.csv >> smoke_log_p2_budget.txt || { stamp smoke_budget_FAILED; exit 1; }
stamp budget713_start
$P run_revision.py --phase budget --seeds 7 13 --modes nothink_sampled_7168 --out eval_rev_budget_s7_13.csv > rev_log_budget713.txt 2>&1 || { stamp budget713_FAILED; exit 1; }
stamp budget713_end
$P run_revision.py --phase context --seeds 7 13 --conditions random_irrelevant_3 rag_k3_neutral --limit 3 --out eval_rev_smoke_p2_context.csv > smoke_log_p2_context.txt 2>&1 && smoke_ok eval_rev_smoke_p2_context.csv >> smoke_log_p2_context.txt || { stamp smoke_context_FAILED; exit 1; }
stamp context713_start
$P run_revision.py --phase context --seeds 7 13 --conditions random_irrelevant_3 rag_k3_neutral --out eval_rev_context_s7_13.csv > rev_log_context713.txt 2>&1 || { stamp context713_FAILED; exit 1; }
stamp context713_end
echo ALL_DONE >> part2_times.txt
