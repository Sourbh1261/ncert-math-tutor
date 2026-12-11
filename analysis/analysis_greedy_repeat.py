"""Greedy repeat vs stored greedy baseline (qwen3-ncert-base, temperature 0, seed 42, 1024 tokens).
Writes paper_tests/T16_greedy_repeat.txt. Tests as in T9/T14: paired sign-flip permutation (10,000), bootstrap CI over
questions (5,000), rng seed 12345, McNemar exact, Wilson 95% CI."""
import csv, os, random
from paper_analyses import mcnemar, wilson

def read(p):
    return list(csv.DictReader(open(p, newline="", encoding="utf-8-sig")))

orig = [r for r in read(os.path.join("results_v2", "eval_v2_annotated.csv")) if r["model"] == "qwen3-ncert-base"]
rep = read(os.path.join("results_v2", "eval_rev_greedy_repeat_annotated.csv")) if os.path.exists(
    os.path.join("results_v2", "eval_rev_greedy_repeat_annotated.csv")) else read("eval_rev_greedy_repeat_annotated.csv")
Q = sorted({r["question_id"] for r in orig})
assert len(Q) == 210
def get(rows, cond):
    d = {r["question_id"]: r for r in rows if r["condition"] == cond}
    assert len(d) == 210, (cond, len(d))
    return d
O = {c: get(orig, c) for c in ("closed_book", "rag_k3")}
R = {c: get(rep, c) for c in ("closed_book", "rag_k3")}
ok = lambda r: r["correctness_manual"] == "correct"
rng = random.Random(12345)
def qtest(d, n=210, n_perm=10000, n_boot=5000):
    obs = sum(d)
    hits = sum(abs(sum(x if rng.random() < 0.5 else -x for x in d)) >= abs(obs) - 1e-12 for _ in range(n_perm))
    b = sorted(100 * sum(d[rng.randrange(len(d))] for _ in d) / n for _ in range(n_boot))
    return 100 * obs / n, b[int(0.025 * n_boot)], b[int(0.975 * n_boot)], (hits + 1) / (n_perm + 1)
L = ["T16  Greedy repeat of the no-thinking baseline  (qwen3-ncert-base, 210 questions, strict = 'correct')",
     "Original = stored run in eval_v2_annotated.csv; repeat = eval_rev_greedy_repeat (same settings, run 2026-11-28).", ""]
L.append("=== 1. Accuracy and label stability ===")
for c in ("closed_book", "rag_k3"):
    a = [ok(O[c][q]) for q in Q]; b = [ok(R[c][q]) for q in Q]
    ka, kb = sum(a), sum(b)
    la, ha = wilson(ka, 210); lb, hb = wilson(kb, 210)
    cc = sum(x and y for x, y in zip(a, b)); cw = sum(x and not y for x, y in zip(a, b))
    wc = sum((not x) and y for x, y in zip(a, b)); ww = sum((not x) and (not y) for x, y in zip(a, b))
    same_text = sum(O[c][q]["model_response"].strip() == R[c][q]["model_response"].strip() for q in Q)
    same_lab3 = sum(O[c][q]["correctness_manual"] == R[c][q]["correctness_manual"] for q in Q)
    L.append(f"  {c:<12} original {100*ka/210:5.1f}% ({ka}/210) [{la:.1f}, {ha:.1f}]   repeat {100*kb/210:5.1f}% ({kb}/210) [{lb:.1f}, {hb:.1f}]"
             f"   difference {100*(kb-ka)/210:+.1f}")
    L.append(f"               strict label changed on {cw + wc} questions: correct->wrong {cw}, wrong->correct {wc}; "
             f"correct->correct {cc}, wrong->wrong {ww}   (McNemar exact p = {mcnemar(wc, cw):.4f})")
    L.append(f"               identical response text on {same_text}/210; identical 3-level label (correct/partial/incorrect) on {same_lab3}/210")
L += ["", "=== 2. H2 re-test: RAG-3 minus closed book, no thinking, greedy (question-level paired test) ==="]
for name, D in (("original run", O), ("repeat run  ", R)):
    d = [int(ok(D["rag_k3"][q])) - int(ok(D["closed_book"][q])) for q in Q]
    e, lo, hi, p = qtest(d)
    g = sum(x > 0 for x in d); l = sum(x < 0 for x in d)
    L.append(f"  {name}: {e:+.1f} points  95% CI [{lo:+.1f}, {hi:+.1f}]  p = {p:.4f}   questions RAG fixed {g}, RAG broke {l}   (McNemar p = {mcnemar(g, l):.4f})")
# pooled over the two greedy runs (question score = mean of the two runs)
d = [(int(ok(O["rag_k3"][q])) + int(ok(R["rag_k3"][q])) - int(ok(O["closed_book"][q])) - int(ok(R["closed_book"][q]))) / 2 for q in Q]
e, lo, hi, p = qtest(d)
L.append(f"  both runs averaged per question: {e:+.1f} points  95% CI [{lo:+.1f}, {hi:+.1f}]  p = {p:.4f}")
L += ["", "=== 3. Questions broken by RAG-3 without thinking (closed correct -> RAG-3 wrong) ==="]
for name, D in (("original", O), ("repeat", R)):
    s = {q for q in Q if ok(D["closed_book"][q]) and not ok(D["rag_k3"][q])}
    L.append(f"  {name}: {len(s)} questions")
so = {q for q in Q if ok(O["closed_book"][q]) and not ok(O["rag_k3"][q])}
sr = {q for q in Q if ok(R["closed_book"][q]) and not ok(R["rag_k3"][q])}
L.append(f"  in both runs: {len(so & sr)}; only in the original: {len(so - sr)}; only in the repeat: {len(sr - so)}")
open(os.path.join("paper_tests", "T16_greedy_repeat.txt"), "w", encoding="utf-8").write("\n".join(L))
print("\n".join(L))
