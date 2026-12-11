"""T15: robustness of the thinking result (untrained Qwen3). New file; reads graded files only.
Writes paper_tests/T15_robustness.txt. Same statistics as T14 / T9: question-level paired sign-flip permutation
test (10,000), bootstrap CI over questions (5,000), rng seed 12345, McNemar exact, Wilson 95% CI.
Run from ncert_pilot/ in the conda env "rag":  python analysis_t15.py
"""
import csv
import math
import os
import random
import statistics

from paper_analyses import mcnemar, wilson

BENCH = os.path.join("benchmark", "benchmark_ch1_14_210q_experiment_FINAL_V5.csv")


def find(name):
    for d in ("results_v2", "."):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    raise SystemExit(f"missing {name}")


def read(p):
    with open(p, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


Q = [r["question_id"] for r in read(BENCH)]
V, RAW = {}, {}


def add(name, rows):
    V[name] = {r["question_id"]: r["correctness_manual"] == "correct" for r in rows}
    RAW[name] = {r["question_id"]: r for r in rows}
    assert len(V[name]) == 210, (name, len(V[name]))


base = read(find("eval_v2_annotated.csv"))
add("1.7B greedy closed", [r for r in base if r["model"] == "qwen3-ncert-base" and r["condition"] == "closed_book"])
add("1.7B greedy RAG-3", [r for r in base if r["model"] == "qwen3-ncert-base" and r["condition"] == "rag_k3"])

samp = read(find("eval_nothink_temp06_seed42_annotated.csv"))
add("1.7B sampled closed", [r for r in samp if r["condition"] == "closed_book"])
add("1.7B sampled RAG-3", [r for r in samp if r["condition"] == "rag_k3"])

t42 = read(find("eval_think_recite_seed42_annotated.csv"))
t7c = read(find("eval_think_extra_seed7_annotated.csv"))
t13c = read(find("eval_think_extra_seed13_annotated.csv"))
t7r = read(find("eval_think_rag3_seed7_annotated.csv"))
t13r = read(find("eval_think_rag3_seed13_annotated.csv"))
add("1.7B think closed s42", [r for r in t42 if r["mode"] == "think" and r["condition"] == "closed_book"])
add("1.7B think closed s7", [r for r in t7c if r["condition"] == "closed_book"])
add("1.7B think closed s13", [r for r in t13c if r["condition"] == "closed_book"])
add("1.7B think RAG-3 s42", [r for r in t42 if r["mode"] == "think" and r["condition"] == "rag_k3"])
add("1.7B think RAG-3 s7", t7r)
add("1.7B think RAG-3 s13", t13r)

s06 = read(find("eval_qwen3_06b_annotated.csv"))
for m, tag in (("qwen3-06b-nothink", "0.6B no-think"), ("qwen3-06b-think", "0.6B think")):
    add(f"{tag} closed", [r for r in s06 if r["model"] == m and r["condition"] == "closed_book"])
    add(f"{tag} RAG-3", [r for r in s06 if r["model"] == m and r["condition"] == "rag_k3"])

SEEDS_CB = ["1.7B think closed s42", "1.7B think closed s7", "1.7B think closed s13"]
SEEDS_R3 = ["1.7B think RAG-3 s42", "1.7B think RAG-3 s7", "1.7B think RAG-3 s13"]

# seed-averaged per-question score (fraction of the 3 seeds in which the question is right)
AVG = {}
for tag, names in (("1.7B think closed (3-seed avg)", SEEDS_CB), ("1.7B think RAG-3 (3-seed avg)", SEEDS_R3)):
    AVG[tag] = {q: statistics.mean(int(V[n][q]) for n in names) for q in Q}

rng = random.Random(12345)


def qtest(d, denom, n_perm=10000, n_boot=5000):
    obs = sum(d)
    hits = sum(abs(sum(x if rng.random() < 0.5 else -x for x in d)) >= abs(obs) - 1e-12 for _ in range(n_perm))
    boots = sorted(100 * sum(d[rng.randrange(len(d))] for _ in d) / denom for _ in range(n_boot))
    return 100 * obs / denom, boots[int(0.025 * n_boot)], boots[int(0.975 * n_boot)], (hits + 1) / (n_perm + 1)


def score(n, q):
    return AVG[n][q] if n in AVG else int(V[n][q])


def compare(a, b):
    d = [score(a, q) - score(b, q) for q in Q]
    e, lo, hi, p = qtest(d, len(Q))
    return e, lo, hi, p, sum(x > 0 for x in d), sum(x < 0 for x in d)


def line(a, b):
    e, lo, hi, p, g, l = compare(a, b)
    s = f"  {a:<32} minus {b:<32} {e:+6.1f}  [{lo:+5.1f}, {hi:+5.1f}]  p={p:.4f}   gained {g:>3}  lost {l:>3}"
    if a not in AVG and b not in AVG:
        s += f"  (McNemar p={mcnemar(g, l):.4f})"
    return s


def acc(n):
    return 100 * sum(V[n].values()) / 210


L = ["T15  Robustness of the thinking result  (untrained Qwen3, 210 questions, strict accuracy = 'correct')",
     "Tests: question-level paired sign-flip permutation (10,000) + bootstrap CI over questions (5,000), as in T14.",
     "Effects in percentage points. 'gained' = right in the first variant, wrong in the second. For seed-averaged",
     "variants the per-question score is the fraction of the 3 seeds (42, 7, 13) in which the answer was right.",
     "Thinking runs sample (temp 0.6, top_p 0.95, top_k 20, num_predict 7168); the greedy baselines use temp 0.\n",
     "=== 1. Accuracy of every variant (Wilson 95% CI) ==="]
for n in V:
    k = sum(V[n].values())
    lo, hi = wilson(k, 210)
    part = sum(1 for r in RAW[n].values() if r["correctness_manual"] == "partial")
    L.append(f"  {n:<28} {acc(n):5.1f}%  ({k}/210)  [{lo:4.1f}, {hi:4.1f}]   partial {part}")

L += ["\n=== 2. Seed noise, Qwen3-1.7B thinking (seeds 42, 7, 13): mean +- SD ==="]
for lab, names in (("think closed", SEEDS_CB), ("think RAG-3", SEEDS_R3)):
    a = [acc(n) for n in names]
    L.append(f"  {lab:<14} " + ", ".join(f"{x:.1f}" for x in a) + f"   mean {statistics.mean(a):.1f}  SD {statistics.stdev(a):.1f}"
             f"  range {min(a):.1f}-{max(a):.1f}")
diffs = [acc(r) - acc(c) for r, c in zip(SEEDS_R3, SEEDS_CB)]
L.append("  RAG-3 minus closed, per seed: " + ", ".join(f"{x:+.1f}" for x in diffs)
         + f"   mean {statistics.mean(diffs):+.1f}  SD {statistics.stdev(diffs):.1f}")
L.append("  Per-seed paired tests (RAG-3 vs closed, same seed):")
for r, c in zip(SEEDS_R3, SEEDS_CB):
    L.append(line(r, c))
L.append("  Same question, different seed (sampling noise on the same condition):")
L.append(line("1.7B think closed s7", "1.7B think closed s42"))
L.append(line("1.7B think closed s13", "1.7B think closed s42"))
L.append(line("1.7B think RAG-3 s7", "1.7B think RAG-3 s42"))
L.append(line("1.7B think RAG-3 s13", "1.7B think RAG-3 s42"))
L.append(line("1.7B think RAG-3 s13", "1.7B think RAG-3 s7"))
L.append("  Seed-averaged (every seed counts, question is the unit):")
L.append(line("1.7B think RAG-3 (3-seed avg)", "1.7B think closed (3-seed avg)"))
L.append(line("1.7B think closed (3-seed avg)", "1.7B greedy closed"))
L.append(line("1.7B think RAG-3 (3-seed avg)", "1.7B greedy RAG-3"))
L.append(line("1.7B think RAG-3 (3-seed avg)", "1.7B greedy closed"))

L += ["\n=== 3. B: does sampling (temp 0.6) alone change the non-thinking model? (qwen3-ncert-base, seed 42) ==="]
L.append(line("1.7B sampled closed", "1.7B greedy closed"))
L.append(line("1.7B sampled RAG-3", "1.7B greedy RAG-3"))
L.append("  RAG-3 vs closed with sampling (compare with greedy: -10.5, p=.003):")
L.append(line("1.7B sampled RAG-3", "1.7B sampled closed"))
L.append("  Thinking vs no thinking when BOTH sample (removes the sampling confound):")
L.append(line("1.7B think closed s42", "1.7B sampled closed"))
L.append(line("1.7B think RAG-3 s42", "1.7B sampled RAG-3"))
L.append(line("1.7B think closed (3-seed avg)", "1.7B sampled closed"))
L.append(line("1.7B think RAG-3 (3-seed avg)", "1.7B sampled RAG-3"))

L += ["\n=== 4. C: Qwen3-0.6B (Q8_0), same prompt and retrieval ==="]
for a, b, lab in (("0.6B think closed", "0.6B no-think closed", "thinking vs no thinking, closed book"),
                  ("0.6B think RAG-3", "0.6B no-think RAG-3", "thinking vs no thinking, RAG-3"),
                  ("0.6B no-think RAG-3", "0.6B no-think closed", "RAG vs closed, no thinking"),
                  ("0.6B think RAG-3", "0.6B think closed", "RAG vs closed, thinking"),
                  ("0.6B think closed", "1.7B greedy closed", "0.6B thinking vs 1.7B greedy closed (size vs thinking)"),
                  ("0.6B think closed", "1.7B think closed (3-seed avg)", "0.6B thinking vs 1.7B thinking (cost of being smaller)")):
    L.append(f"[{lab}]")
    L.append(line(a, b))
L.append("\n  Success rule (>= +3.0 points and p < 0.05 over the best baseline):")
for v, b in (("0.6B think closed", "0.6B no-think closed"), ("0.6B think RAG-3", "0.6B no-think RAG-3")):
    e, lo, hi, p, g, l = compare(v, b)
    L.append(f"    {v} vs {b}: {e:+.1f} [{lo:+.1f}, {hi:+.1f}] p={p:.4f} -> {'SUCCESS' if e >= 3 and p < 0.05 else 'not met'}")
for v, b in (("1.7B think closed s42", "1.7B greedy closed"),):
    e, lo, hi, p, g, l = compare(v, b)
    L.append(f"    (1.7B, for comparison) {v} vs {b}: {e:+.1f} p={p:.4f} -> {'SUCCESS' if e >= 3 and p < 0.05 else 'not met'}")

L += ["\n=== 5. Cost and failures ==="]
for n in ["1.7B think RAG-3 s7", "1.7B think RAG-3 s13", "0.6B think closed", "0.6B think RAG-3",
          "0.6B no-think closed", "0.6B no-think RAG-3", "1.7B sampled closed", "1.7B sampled RAG-3"]:
    rows = list(RAW[n].values())
    tok = [int(float(r["output_tokens"])) for r in rows if r["output_tokens"]]
    lat = [float(r["latency_s"]) for r in rows]
    nf = sum(r["thinking_finished"] == "no" for r in rows)
    nofinal = sum(not r["final_answer_extracted"] for r in rows)
    L.append(f"  {n:<24} tokens mean {statistics.mean(tok):6.0f} max {max(tok):5d} | time mean {statistics.mean(lat):5.1f}s "
             f"total {sum(lat) / 3600:.2f} h | thinking not finished {nf:>2}/210 | no 'Final answer' line {nofinal:>3}")

open(os.path.join("paper_tests", "T15_robustness.txt"), "w", encoding="utf-8").write("\n".join(L))
print("\n".join(L))
