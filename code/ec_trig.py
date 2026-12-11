import csv,re
rows=list(csv.DictReader(open("benchmark/benchmark_ch1_14_210q_experiment_FINAL_V5.csv",encoding="utf-8-sig")))
for r in rows:
    q=r["question"]
    for m in re.finditer(r"\b(?:tan|sin|cos|cot|sec|cosec)\s*\(?[A-Za-z0-9 +\-]*\)?\s*=\s*\(?-?\d+(?:\s*/\s*\d+)?\)?",q):
        print(r["question_id"],"|",m.group(),"| key:",r["reference_answer"][:60])
