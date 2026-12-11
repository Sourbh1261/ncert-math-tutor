"""Sensitivity analysis (EXPLORATORY): per-chapter RAG-3 minus closed book, and H1-H4 recomputed with extraction-affected
chapters excluded. Read-only on every result file; writes sensitivity_chapters.md. Labels = the current ones ('correct' = 1).
Chapter sets fixed here BEFORE looking at the numbers:
  narrow = {8, 9}              (a confirmed key/text error in each: CH8_Q013, CH9_Q009; CH8_Q009 is a text lead)
  wide   = {7, 8, 9, 10, 11, 12}  (every chapter whose keys need a root or pi that is absent from its index chunks, extraction_check.md)
Tests as in the plan: question = unit, sign-flip permutation 10,000, bootstrap 5,000, rng seed 12345.
Run from ncert_pilot/:  python sensitivity_chapters.py"""
import csv, random, re, os, sys, json
# Optional: python sensitivity_chapters.py --labels known_all.json --out sensitivity_chapters_v3_final_labels.md
# Without --labels the stored 'correctness_manual' column is used and the default output is sensitivity_chapters.md (unchanged behaviour).
_a = sys.argv[1:]
LABELS = _a[_a.index("--labels") + 1] if "--labels" in _a else None
OUTF = _a[_a.index("--out") + 1] if "--out" in _a else "sensitivity_chapters.md"
if LABELS:
    from grade_new import key_of
    _K = {(q, a): l for q, a, l in json.load(open(LABELS, encoding="utf-8"))}

R = "results_v2"
def rd(f):
    p = os.path.join(R, f)
    return list(csv.DictReader(open(p, newline="", encoding="utf-8-sig")))
def pick(rows, model, cond, mode=None):
    d = {r["question_id"]: r for r in rows if r["model"] == model and r["condition"] == cond and (mode is None or r.get("mode") == mode)}
    assert len(d) == 210, (model, cond, mode, len(d))
    if LABELS: return {q: int(_K.get((q, key_of(r)), "?") == "c") for q, r in d.items()}
    return {q: int(r["correctness_manual"] == "correct") for q, r in d.items()}
v2 = rd("eval_v2_annotated.csv"); gr = rd("eval_rev_greedy_repeat_annotated.csv"); bl = rd("eval_v2_baselines_annotated.csv")
Q = sorted(pick(v2, "qwen3-ncert-base", "closed_book"))
ch = lambda q: int(re.search(r"CH(\d+)", q).group(1))
A = {c: pick(v2, "qwen3-ncert-base", c) for c in ("closed_book", "rag_k3")}
A2 = {c: pick(gr, "qwen3-ncert-base", c) for c in ("closed_book", "rag_k3")}
g = {c: {q: (A[c][q] + A2[c][q]) / 2 for q in Q} for c in A}            # greedy, average of two runs
t42 = rd("eval_think_recite_seed42_annotated.csv")
T = {"closed_book": [pick(t42, "qwen3-ncert-base-think", "closed_book", "think"),
                     pick(rd("eval_think_extra_seed7_annotated.csv"), "qwen3-ncert-base-think-s7", "closed_book"),
                     pick(rd("eval_think_extra_seed13_annotated.csv"), "qwen3-ncert-base-think-s13", "closed_book")],
     "rag_k3": [pick(t42, "qwen3-ncert-base-think", "rag_k3", "think"),
                pick(rd("eval_think_rag3_seed7_annotated.csv"), "qwen3-ncert-base-think-s7", "rag_k3"),
                pick(rd("eval_think_rag3_seed13_annotated.csv"), "qwen3-ncert-base-think-s13", "rag_k3")]}
th = {c: {q: sum(x[q] for x in T[c]) / 3 for q in Q} for c in T}
# H4: retrieval effect (RAG-3 minus closed) of passage-trained minus plain SFT, 3 seeds (42, 7, 13). Two readings of "Passage SFT" are computed.
b2 = rd("eval_v2_baselines_annotated.csv"); s7 = rd("eval_v2_seed7_annotated.csv"); s13 = rd("eval_v2_seed13_annotated.csv")
def eff(rows, m):
    a, b = pick(rows, m, "rag_k3"), pick(rows, m, "closed_book")
    return {q: a[q] - b[q] for q in Q}
plain = [eff(b2, "qwen3-ncert-plain-sft"), eff(rd("eval_v2_seed7_plainsft_annotated.csv"), "qwen3-ncert-plain-sft-s7"), eff(rd("eval_v2_seed13_plainsft_annotated.csv"), "qwen3-ncert-plain-sft-s13")]
nol = [eff(b2, "qwen3-ncert-method-nolabels"), eff(s7, "qwen3-ncert-method-nolabels-s7"), eff(s13, "qwen3-ncert-method-nolabels-s13")]
ours = [eff(v2, "qwen3-ncert-method-grounded"), eff(s7, "qwen3-ncert-method-grounded-s7"), eff(s13, "qwen3-ncert-method-grounded-s13")]
avg = lambda L: {q: sum(x[q] for x in L) / len(L) for q in Q}
h4a = {q: avg(nol)[q] - avg(plain)[q] for q in Q}; h4b = {q: avg(ours)[q] - avg(plain)[q] for q in Q}

rng = random.Random(12345)
def test(d, qs):
    v = [d[q] for q in qs]; n = len(v); obs = sum(v)
    hits = sum(abs(sum(x if rng.random() < .5 else -x for x in v)) >= abs(obs) - 1e-12 for _ in range(10000))
    b = sorted(100 * sum(v[rng.randrange(n)] for _ in v) / n for _ in range(5000))
    return 100 * obs / n, b[125], b[4875], (hits + 1) / 10001
H = {"H1 thinking minus greedy no-thinking, closed book": {q: th["closed_book"][q] - g["closed_book"][q] for q in Q},
     "H2 RAG-3 minus closed, no thinking (greedy, two runs averaged)": {q: g["rag_k3"][q] - g["closed_book"][q] for q in Q},
     "H3 RAG-3 minus closed, thinking (3 seeds)": {q: th["rag_k3"][q] - th["closed_book"][q] for q in Q},
     "H4a retrieval effect: No-labels (passage-trained) minus Plain SFT (3 seeds)": h4a,
     "H4b retrieval effect: Ours (method-grounded) minus Plain SFT (3 seeds)": h4b}
SETS = {"all 210 (primary population)": set(Q), "excluding Ch 8, 9 (narrow)": {q for q in Q if ch(q) not in (8, 9)},
        "excluding Ch 7-12 (wide)": {q for q in Q if ch(q) not in (7, 8, 9, 10, 11, 12)}}
L = ["# Sensitivity analysis (exploratory): extraction-affected chapters", "",
     "**Exploratory. This does not replace the primary H1 to H4 results on all 210 questions.** Labels: " + (LABELS or "stored correctness_manual as of 2026-11-29") + ".",
     "Chapter sets fixed before computing: narrow = Ch 8, 9 (a confirmed key or text error each); wide = Ch 7 to 12 (keys needing a root or pi absent from the index chunks, see `extraction_check.md`).",
     "Strict accuracy ('correct'). No-thinking = average of two greedy runs (stored A and repeat A'). Thinking = three seeds (42, 7, 13), averaged per question. n=15 per chapter, so single-chapter differences are noisy.", "",
     "## 1. Per chapter: RAG-3 minus closed book (points)", "",
     "| Ch | n | no-think closed | no-think RAG-3 | diff | think closed | think RAG-3 | diff |", "|---|---|---|---|---|---|---|---|"]
for k in range(1, 15):
    qs = [q for q in Q if ch(q) == k]; m = lambda D: 100 * sum(D[q] for q in qs) / len(qs)
    L.append(f"| {k} | {len(qs)} | {m(g['closed_book']):.1f} | {m(g['rag_k3']):.1f} | {m(g['rag_k3']) - m(g['closed_book']):+.1f} | {m(th['closed_book']):.1f} | {m(th['rag_k3']):.1f} | {m(th['rag_k3']) - m(th['closed_book']):+.1f} |")
m = lambda D, qs: 100 * sum(D[q] for q in qs) / len(qs)
L += ["", "## 2. H1 to H4 on all questions and with chapters excluded", "",
      "| hypothesis | population | n | estimate (points) | 95% bootstrap CI | p (sign-flip) |", "|---|---|---|---|---|---|"]
res = {}
for hn, d in H.items():
    for sn, S in SETS.items():
        qs = sorted(S); e, lo, hi, p = test(d, qs); res[(hn, sn)] = (e, lo, hi, p)
        L.append(f"| {hn} | {sn} | {len(qs)} | {e:+.1f} | [{lo:+.1f}, {hi:+.1f}] | {p:.4f} |")
L += ["", "## 3. Does any conclusion change?", ""]
sn_all, sn_n, sn_w = list(SETS)
for hn in H:
    a, n_, w = res[(hn, sn_all)], res[(hn, sn_n)], res[(hn, sn_w)]
    sig = lambda r: "CI excludes 0" if (r[1] > 0 or r[2] < 0) else "CI includes 0"
    same = (a[0] > 0) == (n_[0] > 0) == (w[0] > 0) and sig(a) == sig(n_) == sig(w)
    L.append(f"* {hn}: all {a[0]:+.1f} ({sig(a)}); narrow {n_[0]:+.1f} ({sig(n_)}); wide {w[0]:+.1f} ({sig(w)}). **{'No change in sign or CI verdict.' if same else 'CHANGE in sign or CI verdict, see the row.'}**")
open(OUTF, "w", encoding="utf-8").write("\n".join(L))
print("\n".join(L))
