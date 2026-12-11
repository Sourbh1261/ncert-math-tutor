#!/bin/bash
# FOLLOW-UP QUEUE (not started). Runs only after chain_part2.sh has finished successfully.
# Stage B   : condition B (sampled no thinking, 1,024 tokens), closed book + standard RAG-3, seeds 7 and 13  -> eval_rev_budget_B_s7_13.csv
# Stage CTX : sampled no thinking (T 0.6, 7,168 tokens) for random_irrelevant_3 and neutral RAG-3, seeds 42, 7, 13 -> eval_rev_context_sampled_nothink.csv
# Choose stages with:  STAGES="B CTX" ./followup_part3.sh   (default: both)
cd "c:/Users/Sourbh/OneDrive/Desktop/M.tech/Semester 3/Projects/rag/ncert_pilot"
export PYTHONIOENCODING=utf-8 OLLAMA_HOST=127.0.0.1:11435; P=/c/Users/Sourbh/anaconda3/envs/rag/python.exe
STAGES=${STAGES:-"B CTX"}
stamp(){ echo "$1 $(date +%F' '%T)" >> part3_times.txt; }
# a) wait for the existing chain (never edited): it appends ALL_DONE on success, or a *_FAILED line on failure
while ! grep -q -E "ALL_DONE|FAILED" part2_times.txt 2>/dev/null; do sleep 120; done
grep -q FAILED part2_times.txt && { stamp part3_not_started_chain_failed; exit 1; }
# b) Ollama up? start it if not
up(){ curl -s -m 5 http://127.0.0.1:11435/api/tags >/dev/null; }
if ! up; then
  nohup ollama serve > ollama_part3.log 2>&1 &
  for i in $(seq 1 30); do up && break; sleep 5; done
  up || { stamp part3_ollama_failed; exit 1; }
fi
smoke_ok(){ $P -I -c "
import csv,sys
r=list(csv.DictReader(open('$1',encoding='utf-8-sig')))
bad=[x for x in r if x['model_response'].startswith('[ERROR]')]
print('$1',len(r),'rows',len(bad),'errors'); sys.exit(1 if bad or not r else 0)"; }
for S in $STAGES; do
  if [ "$S" = "B" ]; then
    # d) smoke test first, then the real run
    $P run_revision.py --phase budget --seeds 7 13 --modes nothink_sampled_1024 --limit 3 --out eval_rev_smoke_p3_B.csv > smoke_log_p3_B.txt 2>&1 && smoke_ok eval_rev_smoke_p3_B.csv >> smoke_log_p3_B.txt || { stamp smoke_B_FAILED; exit 1; }
    stamp B_start
    $P run_revision.py --phase budget --seeds 7 13 --modes nothink_sampled_1024 --out eval_rev_budget_B_s7_13.csv > rev_log_B713.txt 2>&1 || { stamp B_FAILED; exit 1; }
    stamp B_end
  fi
  if [ "$S" = "CTX" ]; then
    $P run_revision_sampled_ctx.py --seeds 42 --limit 3 --out eval_rev_smoke_p3_ctx.csv > smoke_log_p3_ctx.txt 2>&1 && smoke_ok eval_rev_smoke_p3_ctx.csv >> smoke_log_p3_ctx.txt || { stamp smoke_CTX_FAILED; exit 1; }
    stamp CTX_start
    $P run_revision_sampled_ctx.py --seeds 42 7 13 --out eval_rev_context_sampled_nothink.csv > rev_log_ctx_sampled.txt 2>&1 || { stamp CTX_FAILED; exit 1; }
    stamp CTX_end
  fi
done
# e) stop Ollama only now (the runner processes are named ollama.exe too)
taskkill //F //IM ollama.exe >/dev/null 2>&1; taskkill //F //IM "ollama app.exe" >/dev/null 2>&1
stamp ollama_stopped
echo FOLLOWUP_DONE >> part3_times.txt
