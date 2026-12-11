"""Rebuild the error-analysis question set on the final labels (known_all.json). Read-only on all existing files.
Rule (identical to error_analysis_build.py): a question is in the set if, in at least one of the two greedy no-thinking runs
(A = results_v2/eval_v2_annotated.csv, A2 = results_v2/eval_rev_greedy_repeat_annotated.csv; model qwen3-ncert-base),
the closed-book answer is labelled correct and the RAG-3 (rag_k3) answer is not correct. Labels via (question_id, key_of(row)) in known_all.json.
Writes error_analysis_v3.csv: old coding carried over for questions that were already coded (coded_by kept), new questions UNCODED, removed ones listed."""
import csv, json
from grade_new import key_of
K = {(q, a): l for q, a, l in json.load(open("known_all.json", encoding="utf-8"))}
def rd(f):
    rows = list(csv.DictReader(open(f, encoding="utf-8-sig")))
    for r in rows: r["_c"] = K.get((r["question_id"], key_of(r)), "?") == "c"
    return rows
runs = {"A": rd("results_v2/eval_v2_annotated.csv"), "A2": rd("results_v2/eval_rev_greedy_repeat_annotated.csv")}
B = {r["question_id"]: r for r in csv.DictReader(open("benchmark/benchmark_ch1_14_210q_experiment_FINAL_V5.csv", encoding="utf-8-sig"))}
D = {(run, c): {r["question_id"]: r for r in runs[run] if r["model"] == "qwen3-ncert-base" and r["condition"] == c} for run in runs for c in ("closed_book", "rag_k3")}
new = {}
for q in B:
    fl = {run: D[(run, "closed_book")][q]["_c"] and not D[(run, "rag_k3")][q]["_c"] for run in runs}
    if any(fl.values()): new[q] = fl
old = {r["question_id"]: r for r in csv.DictReader(open("error_analysis.csv", encoding="utf-8-sig"))}
added = sorted(set(new) - set(old)); removed = sorted(set(old) - set(new)); kept = sorted(set(new) & set(old))
print(len(old), "old;", len(new), "new;", len(kept), "kept;", len(added), "added;", len(removed), "removed")
cols = list(next(iter(old.values())).keys())
out = []
for q in sorted(new):
    fl = new[q]; ra = D[("A", "rag_k3")][q]
    row = {c: "" for c in cols}
    if q in old: row.update(old[q])
    row["question_id"] = q
    row["broken_in"] = "both runs" if all(fl.values()) else ("run A only" if fl["A"] else "repeat run (A2) only")
    row["status_v3"] = "kept (old coding carried over; broken_in refreshed)" if q in old else "NEW: UNCODED (not coded by the agent)"
    if q not in old:
        row.update(chapter=q.split("_")[2][2:], reference_answer=B[q]["reference_answer"][:200], closed_book_final_answer_A=D[("A","closed_book")][q]["final_answer_extracted"],
                   rag3_final_answer_A=ra["final_answer_extracted"], rag3_final_answer_A2=D[("A2","rag_k3")][q]["final_answer_extracted"],
                   gold_chunk_in_top3=ra["gold_in_top_k"], gold_rank=ra["gold_rank"], category="UNCODED", category_meaning="", cause_note="", read_what="", coded_by="")
    out.append(row)
for q in removed:
    row = {c: "" for c in cols}; row.update(old[q]); row["status_v3"] = "REMOVED under final labels (no longer broken in either greedy run); old coding kept for reference"; row["broken_in"] = "none under final labels"
    out.append(row)
w = csv.DictWriter(open("error_analysis_v3.csv", "w", newline="", encoding="utf-8-sig"), fieldnames=cols + ["status_v3"]); w.writeheader(); w.writerows(out)
print("added:", added); print("removed:", removed)
for q in kept:
    o = old[q]["broken_in"]; n = [r for r in out if r["question_id"] == q][0]["broken_in"]
    if o != n: print("broken_in changed", q, o, "->", n)
