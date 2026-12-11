"""T14: thinking vs RAG vs recite (untrained Qwen3-1.7B). New file; reads graded files only.
Writes paper_tests/T14_think_recite.txt. Same statistics as paper_analyses.py T9 (question-level
sign-flip permutation test, bootstrap over questions, rng seed 12345) plus McNemar and Wilson CIs.
Usage: python analysis_t14.py [extra annotated csv ...]   (extra think runs, e.g. seeds 7 / 13)
"""
import csv
import json
import math
import os
import random
import re
import statistics
import sys
from collections import defaultdict

from paper_analyses import mcnemar, wilson

BENCH = os.path.join("benchmark", "benchmark_ch1_14_210q_experiment_FINAL_V5.csv")


def read(p):
    with open(p, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


bench = {r["question_id"]: r for r in read(BENCH)}
Q = list(bench)
base = read(os.path.join("results_v2", "eval_v2_annotated.csv"))
new = read("eval_think_recite_seed42_annotated.csv")

V = {}          # variant name -> {qid: correct(bool)}
RAW = {}        # variant name -> {qid: row}


def add(name, rows):
    V[name] = {r["question_id"]: r["correctness_manual"] == "correct" for r in rows}
    RAW[name] = {r["question_id"]: r for r in rows}
    assert len(V[name]) == 210, (name, len(V[name]))


add("Base closed (no think)", [r for r in base if r["model"] == "qwen3-ncert-base" and r["condition"] == "closed_book"])
add("Base RAG-3 (no think)", [r for r in base if r["model"] == "qwen3-ncert-base" and r["condition"] == "rag_k3"])
add("Recite (no think)", [r for r in new if r["mode"] == "nothink" and r["condition"] == "recite"])
add("Think closed", [r for r in new if r["mode"] == "think" and r["condition"] == "closed_book"])
add("Think RAG-3", [r for r in new if r["mode"] == "think" and r["condition"] == "rag_k3"])
add("Think + recite", [r for r in new if r["mode"] == "think" and r["condition"] == "recite"])

# optional extra runs: annotated csv with mode think, seed != 42 (closed_book / rag_k1 / rag_k5 ...)
for p in sys.argv[1:]:
    rows = read(p)
    for cond in sorted({r["condition"] for r in rows}):
        for seed in sorted({r["seed"] for r in rows if r["condition"] == cond}):
            sub = [r for r in rows if r["condition"] == cond and r["seed"] == seed and r["mode"] == "think"]
            if len(sub) == 210:
                add(f"Think {cond} (seed {seed})", sub)

rng = random.Random(12345)


def qtest(d, denom, n_perm=10000, n_boot=5000):
    obs = sum(d)
    hits = sum(abs(sum(x if rng.random() < 0.5 else -x for x in d)) >= abs(obs) - 1e-12 for _ in range(n_perm))
    boots = sorted(100 * sum(d[rng.randrange(len(d))] for _ in d) / denom for _ in range(n_boot))
    return 100 * obs / denom, boots[int(0.025 * n_boot)], boots[int(0.975 * n_boot)], (hits + 1) / (n_perm + 1)


def compare(a, b, qs=None):
    """effect of a minus b (percentage points), CI, p (question-level), lost/gained, McNemar p."""
    qs = qs or Q
    d = [int(V[a][q]) - int(V[b][q]) for q in qs]
    e, lo, hi, p = qtest(d, len(qs))
    gain = sum(1 for x in d if x > 0)     # right in a, wrong in b
    lost = sum(1 for x in d if x < 0)
    return e, lo, hi, p, gain, lost, mcnemar(gain, lost)


def line(a, b, qs=None):
    e, lo, hi, p, g, l, pm = compare(a, b, qs)
    return (f"  {a:<24} minus {b:<24} {e:+6.1f}  [{lo:+5.1f}, {hi:+5.1f}]  p={p:.4f}   "
            f"gained {g:>3}  lost {l:>3}  (McNemar p={pm:.4f})")


L = ["T14  Thinking vs RAG vs Recite  (untrained Qwen3-1.7B, 210 questions, strict accuracy = 'correct')",
     "Tests: question-level paired sign-flip permutation (10,000) + bootstrap CI over questions (5,000), as in T9.",
     "Effects are percentage points. 'gained' = right in the first variant and wrong in the second; 'lost' = the reverse.",
     "Thinking runs use sampling (temp 0.6, seed 42); non-thinking baselines are greedy (temp 0). Thinking that did",
     "not finish counts as wrong.\n", "=== 1. Accuracy per condition (Wilson 95% CI) ==="]
for n in V:
    k = sum(V[n].values())
    lo, hi = wilson(k, 210)
    part = sum(1 for r in RAW[n].values() if r["correctness_manual"] == "partial")
    L.append(f"  {n:<28} {100 * k / 210:5.1f}%  ({k}/210)  [{lo:4.1f}, {hi:4.1f}]   partial {part}")

L += ["\n=== 2. Paired comparisons ==="]
pairs = [("Think closed", "Base closed (no think)", "thinking vs no thinking, closed book"),
         ("Think RAG-3", "Base RAG-3 (no think)", "thinking vs no thinking, RAG-3"),
         ("Base RAG-3 (no think)", "Base closed (no think)", "RAG vs closed, no thinking (earlier result)"),
         ("Think RAG-3", "Think closed", "RAG vs closed, thinking"),
         ("Recite (no think)", "Base closed (no think)", "recite vs closed, no thinking"),
         ("Recite (no think)", "Base RAG-3 (no think)", "recite vs RAG-3, no thinking"),
         ("Think + recite", "Think closed", "thinking+recite vs thinking closed"),
         ("Think + recite", "Think RAG-3", "thinking+recite vs thinking RAG-3"),
         ("Think + recite", "Recite (no think)", "thinking effect when recitation is supplied"),
         ("Think + recite", "Base closed (no think)", "thinking+recite vs plain closed book")]
for a, b, lab in pairs:
    L.append(f"[{lab}]")
    L.append(line(a, b))

# ---------- success rule ----------
L += ["\n=== 3. Success rule (fixed in advance): gain >= 3.0 points over the best baseline AND p < 0.05 ===",
      "Baseline for a variant = the best of the other variants that do not use that variant's new ingredient."]
rule = [("Think closed", ["Base closed (no think)"], "ingredient: thinking"),
        ("Think RAG-3", ["Base closed (no think)", "Think closed"], "ingredient: retrieval on top of thinking"),
        ("Recite (no think)", ["Base closed (no think)", "Base RAG-3 (no think)"], "ingredient: recitation"),
        ("Think + recite", ["Base closed (no think)", "Base RAG-3 (no think)", "Think closed", "Think RAG-3"],
         "ingredient: recitation on top of thinking (baseline includes every other variant)")]
for v, bl, why in rule:
    best = max(bl, key=lambda n: sum(V[n].values()))
    e, lo, hi, p, g, l, pm = compare(v, best)
    ok = e >= 3.0 and p < 0.05
    L.append(f"  {v:<22} vs best baseline '{best}' ({100 * sum(V[best].values()) / 210:.1f}%): "
             f"{e:+.1f} [{lo:+.1f}, {hi:+.1f}] p={p:.4f}  -> {'SUCCESS' if ok else 'not met'}   ({why})")

# ---------- recite audit sensitivity ----------
aud = {r["question_id"]: r for r in read("recitation_audit.csv")}
clean = [q for q in Q if not aud[q]["shared_question_numbers_2plus_digits"]
         and not aud[q]["answer_numbers_in_recitation"] and aud[q]["reference_answer_verbatim"] != "True"]
L += [f"\n=== 4. Recitation audit sensitivity: questions whose recitation shares NO 2+-digit number with the question,",
      f"      no number of the reference answer, and does not contain the reference answer (n={len(clean)} of 210) ==="]
for n in ["Base closed (no think)", "Base RAG-3 (no think)", "Recite (no think)", "Think closed", "Think + recite"]:
    k = sum(V[n][q] for q in clean)
    lo, hi = wilson(k, len(clean))
    L.append(f"  {n:<28} {100 * k / len(clean):5.1f}%  ({k}/{len(clean)})  [{lo:4.1f}, {hi:4.1f}]")
L.append(line("Recite (no think)", "Base closed (no think)", clean).replace("  Recite", "  [clean subset] Recite"))
L.append(line("Think + recite", "Think closed", clean).replace("  Think + recite", "  [clean subset] Think + recite"))
leak = [q for q in Q if q not in clean]
L.append(f"  Leaky recitations (n={len(leak)}): recite accuracy {100 * sum(V['Recite (no think)'][q] for q in leak) / len(leak):.1f}% "
         f"vs base closed {100 * sum(V['Base closed (no think)'][q] for q in leak) / len(leak):.1f}% on the same questions")

# ---------- cost ----------
L += ["\n=== 5. Thinking cost (per answer) ==="]
for n, mode_filter in [("Think closed", None), ("Think RAG-3", None), ("Think + recite", None)]:
    rows = list(RAW[n].values())
    tok = [int(float(r["output_tokens"])) for r in rows if r["output_tokens"]]
    lat = [float(r["latency_s"]) for r in rows]
    th = [int(r["thinking_tokens_est"]) for r in rows if r.get("thinking_tokens_est")]
    nf = sum(r["thinking_finished"] == "no" for r in rows)
    L.append(f"  {n:<16} output tokens mean {statistics.mean(tok):6.0f} median {statistics.median(tok):6.0f} max {max(tok):5d} | "
             f"time mean {statistics.mean(lat):5.1f}s median {statistics.median(lat):5.1f}s max {max(lat):5.0f}s total {sum(lat) / 3600:.2f} h | "
             f"thinking words mean {statistics.mean(th):5.0f} | thinking NOT finished {nf}/210 ({100 * nf / 210:.1f}%)")
for n in ["Recite (no think)"]:
    rows = list(RAW[n].values())
    tok = [int(float(r["output_tokens"])) for r in rows if r["output_tokens"]]
    lat = [float(r["latency_s"]) for r in rows]
    L.append(f"  {n:<16} output tokens mean {statistics.mean(tok):6.0f} | time mean {statistics.mean(lat):5.1f}s total {sum(lat) / 3600:.2f} h")
base_lat = [float(r["latency_s"]) for r in base if r["model"] == "qwen3-ncert-base" and r["condition"] == "closed_book"]
L.append(f"  Base closed (no think) time mean {statistics.mean(base_lat):.1f}s  -> thinking closed is "
         f"{statistics.mean(float(r['latency_s']) for r in RAW['Think closed'].values()) / statistics.mean(base_lat):.1f}x slower")
unfin = [(n, q) for n in ("Think closed", "Think RAG-3", "Think + recite") for q, r in RAW[n].items() if r["thinking_finished"] == "no"]
L.append(f"  Unfinished (counted wrong): {len(unfin)} -> " + ", ".join(f"{n.split()[-1]}:{q[9:]}" for n, q in unfin))

# ---------- by chapter / question type for thinking ----------
L += ["\n=== 6. Where thinking helps: accuracy by chapter (Base closed -> Think closed -> Think RAG-3) ==="]
by = defaultdict(list)
for q in Q:
    by[int(re.search(r"CH(\d+)", q).group(1))].append(q)
for ch in sorted(by):
    qq = by[ch]
    f = lambda n: 100 * sum(V[n][q] for q in qq) / len(qq)
    L.append(f"  CH{ch:<3} n={len(qq):<3} {f('Base closed (no think)'):5.1f} -> {f('Think closed'):5.1f} -> {f('Think RAG-3'):5.1f}   recite {f('Recite (no think)'):5.1f}  think+recite {f('Think + recite'):5.1f}")

# ---------- extras: seed noise and retrieval depth under thinking ----------
if "Think closed_book (seed 7)" in V or "Think rag_k1 (seed 42)" in V:
    L += ["\n=== 7. Extras: seed noise (thinking closed book) and retrieval depth under thinking ==="]
    cb = [n for n in ["Think closed", "Think closed_book (seed 7)", "Think closed_book (seed 13)"] if n in V]
    accs = [100 * sum(V[n].values()) / 210 for n in cb]
    if len(accs) > 1:
        L.append(f"  Thinking closed book, seeds {', '.join(cb)}: " + ", ".join(f"{a:.1f}" for a in accs)
                 + f"  mean {statistics.mean(accs):.1f}  sd {statistics.stdev(accs):.1f}")
        L.append(line(cb[1], cb[0]).replace("  ", "  [seed noise] ", 1))
        if len(cb) > 2:
            L.append(line(cb[2], cb[0]).replace("  ", "  [seed noise] ", 1))
    for n in ["Think rag_k1 (seed 42)", "Think RAG-3", "Think rag_k5 (seed 42)"]:
        if n in V:
            L.append(line(n, "Think closed"))
    for n in ["Think rag_k1 (seed 42)", "Think rag_k5 (seed 42)"]:
        if n in V:
            e, lo, hi, p, g, l, pm = compare(n, "Think closed")
            L.append(f"  success rule for {n} vs Think closed: {e:+.1f} p={p:.4f} -> {'SUCCESS' if e >= 3 and p < 0.05 else 'not met'}")
    for n in ["Think rag_k1 (seed 42)", "Think rag_k5 (seed 42)"]:
        if n in RAW:
            nf = sum(r["thinking_finished"] == "no" for r in RAW[n].values())
            L.append(f"  {n}: thinking not finished {nf}/210")

open(os.path.join("paper_tests", "T14_think_recite.txt"), "w", encoding="utf-8").write("\n".join(L))
print("\n".join(L))
