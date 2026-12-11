"""T16: original vs number-perturbed questions (contamination control). Reads graded files only.
Usage: python analysis_perturbed.py    -> paper_tests/T16_perturbed.txt
Needs eval_perturbed_seed42_annotated.csv, results_v2/eval_v2_annotated.csv and
eval_think_recite_seed42_annotated.csv (looked for in this folder and in results_v2/).
"""
import csv
import os
import random
import statistics

csv.field_size_limit(10 ** 9)


def find(name):
    for p in (name, os.path.join("results_v2", name)):
        if os.path.exists(p):
            return p
    raise SystemExit(f"{name} not found here or in results_v2/")


def read(name):
    with open(find(name), newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


pert = read("eval_perturbed_seed42_annotated.csv")
base = [r for r in read("eval_v2_annotated.csv") if r["model"] == "qwen3-ncert-base"]
think = [r for r in read("eval_think_recite_seed42_annotated.csv") if r["mode"] == "think"]
ok = lambda r: r["correctness_manual"] == "correct"

CONDS = [("nothink", "closed_book", "No thinking, closed book"), ("nothink", "rag_k3", "No thinking, RAG-3"),
         ("think", "closed_book", "Thinking, closed book"), ("think", "rag_k3", "Thinking, RAG-3")]
P, O = {}, {}
for mode, cond, _ in CONDS:
    P[mode, cond] = {r["base_question_id"]: ok(r) for r in pert if r["mode"] == mode and r["condition"] == cond}
    src = base if mode == "nothink" else think
    O[mode, cond] = {r["question_id"]: ok(r) for r in src if r["condition"] == cond}
Q = sorted(P["nothink", "closed_book"])
n = len(Q)
for k in P:
    assert set(P[k]) == set(Q), f"perturbed run incomplete for {k}: {len(P[k])} of {n}"
    assert all(q in O[k] for q in Q), k

rng = random.Random(12345)


def qtest(d, n_perm=10000, n_boot=5000):
    obs = sum(d)
    hits = sum(abs(sum(x if rng.random() < 0.5 else -x for x in d)) >= abs(obs) - 1e-12 for _ in range(n_perm))
    boots = sorted(100 * sum(d[rng.randrange(len(d))] for _ in d) / len(d) for _ in range(n_boot))
    return 100 * obs / len(d), boots[int(0.025 * n_boot)], boots[int(0.975 * n_boot)], (hits + 1) / (n_perm + 1)


def fmt(d):
    e, lo, hi, p = qtest(d)
    return f"{e:+6.1f} [{lo:+6.1f}, {hi:+6.1f}] p={p:.4f}  gained {sum(x > 0 for x in d)} lost {sum(x < 0 for x in d)}"


acc = lambda D: 100 * sum(D[q] for q in Q) / n
L = [f"T16  Original vs number-perturbed questions (untrained Qwen3-1.7B, n = {n} questions, strict accuracy)",
     "Perturbed = same wording, new numbers, answers computed by verified templates. Same models, prompt, index.",
     "Tests: question-level paired sign-flip permutation + bootstrap CI, as in T9/T14. Thinking: seed 42.\n",
     "=== 1. Accuracy on the same questions: original numbers vs new numbers ===",
     f"  {'condition':<28}{'original':>9}{'perturbed':>11}   perturbed minus original"]
for mode, cond, name in CONDS:
    k = (mode, cond)
    L.append(f"  {name:<28}{acc(O[k]):8.1f}%{acc(P[k]):10.1f}%   " + fmt([int(P[k][q]) - int(O[k][q]) for q in Q]))

L.append("\n=== 2. Do the main findings hold on the perturbed questions? ===")
pairs = [(("think", "closed_book"), ("nothink", "closed_book"), "thinking minus no thinking, closed book"),
         (("think", "rag_k3"), ("nothink", "rag_k3"), "thinking minus no thinking, RAG-3"),
         (("nothink", "rag_k3"), ("nothink", "closed_book"), "RAG-3 minus closed book, no thinking"),
         (("think", "rag_k3"), ("think", "closed_book"), "RAG-3 minus closed book, thinking")]
for a, b, name in pairs:
    L.append(f"  {name}")
    L.append("     original : " + fmt([int(O[a][q]) - int(O[b][q]) for q in Q]))
    L.append("     perturbed: " + fmt([int(P[a][q]) - int(P[b][q]) for q in Q]))
    L.append("     change in the effect (perturbed minus original): "
             + fmt([(int(P[a][q]) - int(P[b][q])) - (int(O[a][q]) - int(O[b][q])) for q in Q]))

L.append("\n=== 3. Cost on the perturbed questions (per answer) ===")
for mode, cond, name in CONDS:
    rows = [r for r in pert if r["mode"] == mode and r["condition"] == cond]
    lat = [float(r["latency_s"]) for r in rows]
    tok = [float(r["output_tokens"]) for r in rows if r["output_tokens"]]
    nf = sum(r["thinking_finished"] == "no" for r in rows)
    L.append(f"  {name:<28} time mean {statistics.mean(lat):5.1f} s   output tokens mean {statistics.mean(tok):6.0f}"
             + (f"   thinking not finished {nf}/{len(rows)}" if mode == "think" else ""))
rag = [r for r in pert if r["condition"] == "rag_k3" and r["mode"] == "nothink"]
sh = [int(r["chunks_shared_with_original"]) for r in rag if r["chunks_shared_with_original"] != ""]
if sh:
    L.append(f"  Retrieved chunks shared with the original question's top 3: mean {statistics.mean(sh):.2f} of 3")

os.makedirs("paper_tests", exist_ok=True)
open(os.path.join("paper_tests", "T16_perturbed.txt"), "w", encoding="utf-8").write("\n".join(L))
print("\n".join(L))
