import csv, json, re
from grade_new import key_of
K = {(q, a): l for q, a, l in json.load(open("known_all.json", encoding="utf-8"))}
def rd(f):
    rows = list(csv.DictReader(open(f, encoding="utf-8-sig")))
    for r in rows: r["_c"] = K.get((r["question_id"], key_of(r)), "?") == "c"
    return rows
runs = {"A": rd("results_v2/eval_v2_annotated.csv"), "A2": rd("results_v2/eval_rev_greedy_repeat_annotated.csv")}
B = {r["question_id"]: r for r in csv.DictReader(open("benchmark/benchmark_ch1_14_210q_experiment_FINAL_V5.csv", encoding="utf-8-sig"))}
def g(run, cond):
    return {r["question_id"]: r for r in runs[run] if r["model"] == "qwen3-ncert-base" and r["condition"] == cond}
D = {(run, c): g(run, c) for run in runs for c in ("closed_book", "rag_k3")}
broken = {}
for q in B:
    fl = {run: D[(run, "closed_book")][q]["_c"] and not D[(run, "rag_k3")][q]["_c"] for run in runs}
    if any(fl.values()): broken[q] = fl
print(len(broken), "questions broken in at least one run;", sum(all(v.values()) for v in broken.values()), "in both")
out = []
for q, fl in sorted(broken.items()):
    ra, rb = D[("A", "rag_k3")][q], D[("A2", "rag_k3")][q]
    out.append(dict(question_id=q, broken_in_A=fl["A"], broken_in_A2=fl["A2"], reference=B[q]["reference_answer"][:200],
                    gold_in_top3_A=ra["gold_in_top_k"], gold_rank_A=ra["gold_rank"], retrieved_A=ra["retrieved_chunk_ids"],
                    closed_final_A=D[("A", "closed_book")][q]["final_answer_extracted"], rag_final_A=ra["final_answer_extracted"], rag_final_A2=rb["final_answer_extracted"],
                    rag_response_A=ra["model_response"], rag_response_A2=rb["model_response"], closed_response_A=D[("A", "closed_book")][q]["model_response"]))
json.dump(out, open("error_analysis_raw.json", "w", encoding="utf-8"))
for i, o in enumerate(out):
    print(f"#{i} {o['question_id'][9:]} brokenA={o['broken_in_A']} A2={o['broken_in_A2']} gold_in_top3={o['gold_in_top3_A']} rank={o['gold_rank_A']} | REF {o['reference'][:70]}\n   CLOSED: {o['closed_final_A'][:90]}\n   RAG A : {o['rag_final_A'][:130]}\n   RAG A2: {o['rag_final_A2'][:130]}")
