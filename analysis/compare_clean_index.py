"""Clean index (root signs and pi preserved) vs old index, RAG-3 without thinking, sampled (nothink_sampled_7168, seeds 42, 7, 13).
Labels from the given label file (default known_all.json = key-corrected + tolerance rule). Exploratory; no Holm.
    python compare_clean_index.py [labels.json] [out.md]
The closed-book baseline is the existing condition C closed book (it does not use the index)."""
import collections, csv, json, os, random, re, sys
from grade_new import key_of
LAB = sys.argv[1] if len(sys.argv) > 1 else "known_all.json"
OUT = sys.argv[2] if len(sys.argv) > 2 else "clean_index_comparison.md"
K = {(q, a): l for q, a, l in json.load(open(LAB, encoding="utf-8"))}
def rd(name):
    p = os.path.join("results_v2", name + "_annotated.csv")
    if not os.path.exists(p): p = name + "_annotated.csv"
    rows = list(csv.DictReader(open(p, newline="", encoding="utf-8-sig")))
    for r in rows: r["_c"] = int(K.get((r["question_id"], key_of(r)), {"correct": "c"}.get(r["correctness_manual"], "i")) == "c")
    return rows
def sc(rows, cond, seed): return {r["question_id"]: r["_c"] for r in rows if r["condition"] == cond and str(r["seed"]) == str(seed)}
b42, b713, new = rd("eval_rev_budget"), rd("eval_rev_budget_s7_13"), rd("eval_rev_clean_index_rag3")
S = (42, 7, 13)
cl = [sc(b42 if s == 42 else b713, "closed_book", s) for s in S]
old = [sc(b42 if s == 42 else b713, "rag_k3", s) for s in S]
nw = [sc(new, "rag_k3", s) for s in S]
Q = sorted(cl[0]); assert len(Q) == 210 and all(len(x) == 210 for x in cl + old + nw)
avg = lambda L: {q: sum(d[q] for d in L) / len(L) for q in Q}
CL, OL, NW = avg(cl), avg(old), avg(nw)
ch = lambda q: int(re.search(r"CH(\d+)", q).group(1))
def test(d):
    rng = random.Random(12345); v = list(d.values()); n = len(v); obs = sum(v)
    hits = sum(abs(sum(x if rng.random() < .5 else -x for x in v)) >= abs(obs) - 1e-12 for _ in range(10000))
    bs = sorted(100 * sum(v[rng.randrange(n)] for _ in v) / n for _ in range(5000))
    return 100 * obs / n, bs[125], bs[4874], (hits + 1) / 10001
m = lambda D, qs: 100 * sum(D[q] for q in qs) / len(qs)
L = ["# Clean-index check: RAG-3, no thinking, sampled (7,168 tokens), seeds 42, 7, 13 (exploratory)", "",
     f"Labels: `{LAB}`. Old index = `chroma_db` (727 chunks, no root signs, pi as 'p'); new index = `chroma_db_clean` (721 chunks, root signs and pi preserved). Same questions, prompt, model, sampling and seeds; closed book = existing condition C (does not use the index). Strict accuracy, seeds averaged per question.", "",
     "## Per chapter: RAG-3 minus closed book (points)", "", "| Ch | n | closed book | RAG-3 old index | RAG-3 new index | old minus closed | new minus closed | new minus old |", "|---|---|---|---|---|---|---|---|"]
for k in range(1, 15):
    qs = [q for q in Q if ch(q) == k]
    L.append(f"| {k} | {len(qs)} | {m(CL, qs):.1f} | {m(OL, qs):.1f} | {m(NW, qs):.1f} | {m(OL, qs) - m(CL, qs):+.1f} | {m(NW, qs) - m(CL, qs):+.1f} | {m(NW, qs) - m(OL, qs):+.1f} |")
L.append(f"| all | 210 | {m(CL, Q):.1f} | {m(OL, Q):.1f} | {m(NW, Q):.1f} | {m(OL, Q) - m(CL, Q):+.1f} | {m(NW, Q) - m(CL, Q):+.1f} | {m(NW, Q) - m(OL, Q):+.1f} |")
root = [q for q in Q if ch(q) in (7, 8, 9, 10, 11, 12)]; rest = [q for q in Q if q not in root]
L += ["", f"Chapters 7 to 12 (root or pi dependent keys, n={len(root)}): old minus closed {m(OL, root) - m(CL, root):+.1f}, new minus closed {m(NW, root) - m(CL, root):+.1f}, new minus old {m(NW, root) - m(OL, root):+.1f}.",
      f"Chapters 1 to 6 and 13, 14 (n={len(rest)}): old minus closed {m(OL, rest) - m(CL, rest):+.1f}, new minus closed {m(NW, rest) - m(CL, rest):+.1f}, new minus old {m(NW, rest) - m(OL, rest):+.1f}.", "",
      "## Paired tests (question = unit, sign-flip 10,000, bootstrap 5,000, seed 12345)", "", "| comparison | estimate | 95% CI | p |", "|---|---|---|---|"]
for name, d in (("RAG-3 old index minus closed book", {q: OL[q] - CL[q] for q in Q}), ("RAG-3 new index minus closed book", {q: NW[q] - CL[q] for q in Q}), ("RAG-3 new index minus old index", {q: NW[q] - OL[q] for q in Q}),
                ("new minus old, chapters 7-12 only", {q: NW[q] - OL[q] for q in root}), ("new minus closed, chapters 7-12 only", {q: NW[q] - CL[q] for q in root})):
    t = test(d); L.append(f"| {name} | {t[0]:+.1f} | [{t[1]:+.1f}, {t[2]:+.1f}] | {t[3]:.4f} |")
# retrieval
def top(rows, s): return {r["question_id"]: r["retrieved_chunk_ids"].split(";") for r in rows if r["condition"] == "rag_k3" and str(r["seed"]) == str(s)}
to, tn = top(b42, 42), top(new, 42)
ctxold = {r["question_id"]: r["context_text"] for r in b42 if r["condition"] == "rag_k3"}; ctxnew = {r["question_id"]: r["context_text"] for r in new if r["condition"] == "rag_k3" and str(r["seed"]) == "42"}
gold = lambda rows: collections.Counter(r["gold_in_top_k"] for r in rows if r["condition"] == "rag_k3" and str(r["seed"]) == "42")
same_text = sum(ctxold[q].strip() == ctxnew[q].strip() for q in Q)
L += ["", "## Retrieval", "", f"* Gold chunk in the top 3 (seed-42 rows; old index uses its own gold-chunk matching on 727 chunks, new on 721): old {dict(gold(b42))}, new {dict(gold(new))}.",
      f"* Questions whose three retrieved passages are word-for-word identical in both indexes: {same_text}/210 (chunk boundaries moved because words were added or removed).",
      f"* Passages with a root sign or pi in the context text, new index: {sum(('√' in c) or ('π' in c) for c in ctxnew.values())}/210 questions; old index: {sum(('√' in c) or ('π' in c) for c in ctxold.values())}/210."]
open(OUT, "w", encoding="utf-8").write("\n".join(L)); print("\n".join(L))
