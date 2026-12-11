"""Phase 4 statistical analysis (fixed plan, part 2). One script; the label source is an argument.

    python run_phase4_analysis.py --labels known_all.json --out statistical_analysis_v1_current_labels.md
    (after the key / tolerance changes:  --labels known_all_corrected.json --out statistical_analysis_v2.md)

Labels: every graded row is re-labelled from the given known_all-style JSON ([question_id, normalised final answer, c/p/i]) with the
same key function as grade_new.py, so the annotated CSVs are never modified. 'correct' (c) = 1, partial and incorrect = 0 (strict accuracy).
Plan (fixed in advance, nothing here was chosen after seeing data):
  unit = question (n=210; 84 for distractor sets); multi-seed cells are averaged per question over seeds first;
  paired sign-flip permutation test (10,000), bootstrap CI over questions (5,000), a fresh Random(12345) per test;
  primary family Holm over H1-H4; secondary family Holm over S2-S5; everything else exploratory (no Holm, no adjustment).
Read-only on all result files. Run from ncert_pilot/ with the 'rag' environment."""
import argparse, collections, csv, datetime, json, os, random, re, statistics, sys
from grade_new import key_of

ap = argparse.ArgumentParser()
ap.add_argument("--labels", default="known_all.json")
ap.add_argument("--out", default="statistical_analysis_v1_current_labels.md")
args = ap.parse_args()
KNOWN = {(q, a): l for q, a, l in json.load(open(args.labels, encoding="utf-8"))}
MISSING = collections.Counter()
Q210 = None


def rd(name):
    p = os.path.join("results_v2", name + "_annotated.csv")
    if not os.path.exists(p):
        p = name + "_annotated.csv"
    if not os.path.exists(p):
        return None
    rows = list(csv.DictReader(open(p, newline="", encoding="utf-8-sig")))
    for r in rows:
        l = KNOWN.get((r["question_id"], key_of(r)))
        if l is None:
            MISSING[name] += 1
            r["_c"] = int(r["correctness_manual"] == "correct")
            r["_lab"] = r["correctness_manual"]
        else:
            r["_c"] = int(l == "c"); r["_lab"] = {"c": "correct", "p": "partial", "i": "incorrect"}[l]
    return rows


def sel(rows, model=None, cond=None, mode=None, seed=None, variant=None):
    out = []
    for r in rows or []:
        if model and r["model"] != model: continue
        if cond and r["condition"] != cond: continue
        if mode and r.get("mode") != mode: continue
        if seed is not None and str(r.get("seed")) != str(seed): continue
        if variant and r.get("prompt_variant", "standard") != variant: continue
        out.append(r)
    return out


def sc(rows):
    d = {r["question_id"]: r["_c"] for r in rows}
    assert len(d) == len(rows), "duplicate question ids"
    return d


def avg(ds):
    qs = ds[0].keys()
    for d in ds: assert d.keys() == qs
    return {q: sum(d[q] for d in ds) / len(ds) for q in qs}


def diff(a, b, qs=None):
    qs = sorted(a.keys() & b.keys()) if qs is None else qs
    return {q: a[q] - b[q] for q in qs}


def test(d):
    rng = random.Random(12345)
    v = list(d.values()); n = len(v); obs = sum(v)
    hits = sum(abs(sum(x if rng.random() < .5 else -x for x in v)) >= abs(obs) - 1e-12 for _ in range(10000))
    bs = sorted(100 * sum(v[rng.randrange(n)] for _ in v) / n for _ in range(5000))
    return 100 * obs / n, bs[125], bs[4874], (hits + 1) / 10001, n


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i]); adj = [0] * len(ps); run = 0
    for rank, i in enumerate(order):
        run = max(run, min(1, (len(ps) - rank) * ps[i])); adj[i] = run
    return adj


def fmt(t):
    return f"{t[0]:+.1f} | [{t[1]:+.1f}, {t[2]:+.1f}] | {t[3]:.4f} | {t[4]}"


def acc(d): return 100 * sum(d.values()) / len(d)


# ---------------- data ----------------
v2 = rd("eval_v2"); gr = rd("eval_rev_greedy_repeat"); samp = rd("eval_nothink_temp06_seed42")
bud42 = rd("eval_rev_budget"); bud713 = rd("eval_rev_budget_s7_13")
t42 = rd("eval_think_recite_seed42"); t7c = rd("eval_think_extra_seed7"); t13c = rd("eval_think_extra_seed13")
t7r = rd("eval_think_rag3_seed7"); t13r = rd("eval_think_rag3_seed13")
ctx42 = rd("eval_rev_context"); ctx713 = rd("eval_rev_context_s7_13"); ctxs = rd("eval_rev_context_sampled_nothink")
frc = rd("eval_rev_forcing")
BASE, THK = "qwen3-ncert-base", "qwen3-ncert-base-think"
G = {c: [sc(sel(v2, BASE, c)), sc(sel(gr, BASE, c))] for c in ("closed_book", "rag_k3")}      # greedy runs: stored, repeat
Q = sorted(G["closed_book"][0]); assert len(Q) == 210
B = {c: sc(sel(samp, BASE, c)) for c in ("closed_book", "rag_k3")}                             # B: sampled, 1,024, seed 42
C = {c: [sc(sel(bud42, BASE, c, seed=42))] + [sc(sel(bud713, BASE, c, seed=s)) for s in (7, 13)] for c in ("closed_book", "rag_k3")}
D = {"closed_book": [sc(sel(t42, THK, "closed_book", "think")), sc(sel(t7c, "qwen3-ncert-base-think-s7", "closed_book")), sc(sel(t13c, "qwen3-ncert-base-think-s13", "closed_book"))],
     "rag_k3": [sc(sel(t42, THK, "rag_k3", "think")), sc(sel(t7r, "qwen3-ncert-base-think-s7", "rag_k3")), sc(sel(t13r, "qwen3-ncert-base-think-s13", "rag_k3"))]}
SEEDS = (42, 7, 13)
def tk(cond, variant="standard"):
    out = []
    for s in SEEDS:
        rows = sel(ctx42 if s == 42 else ctx713, THK, cond, "think", s, variant)
        out.append(sc(rows))
    return out
TH_NEUT, TH_R3, TH_R1 = tk("rag_k3", "neutral"), tk("random_irrelevant_3"), None
TH_R1 = [sc(sel(ctx42, THK, "random_irrelevant", "think", 42))]
TH_OR = sc(sel(ctx42, THK, "oracle", "think", 42)); TH_DI = sc(sel(ctx42, THK, "distractor", "think", 42)); TH_OD = sc(sel(ctx42, THK, "oracle_plus_distractor", "think", 42))
GR_CTX = {n: [sc(sel(ctx42, BASE, c, "nothink", 42, v))] + [sc(sel(ctx713, BASE, c, "nothink", s, v)) for s in (7, 13)] for n, (c, v) in
          {"random3": ("random_irrelevant_3", "standard"), "neutral": ("rag_k3", "neutral")}.items()}
GR_R1 = sc(sel(ctx42, BASE, "random_irrelevant", "nothink", 42))
CTX_READY = ctxs is not None and len(ctxs) == 1260
if CTX_READY:
    SNC = {"random3": [sc(sel(ctxs, BASE, "random_irrelevant_3", None, s, "standard")) for s in SEEDS],
           "neutral": [sc(sel(ctxs, BASE, "rag_k3", None, s, "neutral")) for s in SEEDS]}

L = [f"# Statistical analysis (Phase 4): {os.path.basename(args.out)}", "",
     f"Generated {datetime.datetime.now():%Y-%m-%d %H:%M}. Label source: `{args.labels}`. Script: `run_phase4_analysis.py` (plan fixed in advance; nothing was chosen after seeing data).",
     "Strict accuracy (correct = 1; partial and incorrect = 0). Unit = question; seeds averaged per question first; paired sign-flip permutation test (10,000), bootstrap 95% CI over questions (5,000), a fresh `Random(12345)` for every test. Differences are in percentage points.",
     f"Rows whose label was not found in the label source (fell back to the stored annotation): {dict(MISSING) or 'none'}.", ""]
if not CTX_READY:
    L += [f"**PENDING:** `eval_rev_context_sampled_nothink.csv` is not complete ({0 if ctxs is None else len(ctxs)}/1260 rows); S4, S5 and the sampled no-thinking neutral/random rows are not computed in this run.", ""]

# ---------------- 1. primary ----------------
H1 = diff(avg(D["closed_book"]), G["closed_book"][0]); H1b = diff(avg(D["closed_book"]), avg(G["closed_book"]))
H2 = diff(G["rag_k3"][0], G["closed_book"][0]); H2b = diff(avg(G["rag_k3"]), avg(G["closed_book"]))
H3 = diff(avg(D["rag_k3"]), avg(D["closed_book"]))
# H4 as in paper_analyses (analysis C): retrieval effect = mean(RAG-1/3/5) - closed, passage-trained (No-labels) minus Plain SFT, 3 seeds paired
b2 = rd("eval_v2_baselines"); s7 = rd("eval_v2_seed7"); s13 = rd("eval_v2_seed13"); p7 = rd("eval_v2_seed7_plainsft"); p13 = rd("eval_v2_seed13_plainsft")
def eff(rows, m, conds=("rag_k1", "rag_k3", "rag_k5")):
    cb = sc(sel(rows, m, "closed_book")); out = {}
    ra = [sc(sel(rows, m, c)) for c in conds]
    return {q: sum(r[q] for r in ra) / len(ra) - cb[q] for q in cb}
PL = [eff(b2, "qwen3-ncert-plain-sft"), eff(p7, "qwen3-ncert-plain-sft-s7"), eff(p13, "qwen3-ncert-plain-sft-s13")]
NL = [eff(b2, "qwen3-ncert-method-nolabels"), eff(s7, "qwen3-ncert-method-nolabels-s7"), eff(s13, "qwen3-ncert-method-nolabels-s13")]
H4 = {q: avg(NL)[q] - avg(PL)[q] for q in Q}
PL3 = [eff(b2, "qwen3-ncert-plain-sft", ("rag_k3",)), eff(p7, "qwen3-ncert-plain-sft-s7", ("rag_k3",)), eff(p13, "qwen3-ncert-plain-sft-s13", ("rag_k3",))]
NL3 = [eff(b2, "qwen3-ncert-method-nolabels", ("rag_k3",)), eff(s7, "qwen3-ncert-method-nolabels-s7", ("rag_k3",)), eff(s13, "qwen3-ncert-method-nolabels-s13", ("rag_k3",))]
H4_3 = {q: avg(NL3)[q] - avg(PL3)[q] for q in Q}
prim = [("H1 thinking (3-seed mean) minus greedy no-thinking (stored run), closed book", H1),
        ("H2 RAG-3 minus closed book, no thinking, greedy (stored run)", H2),
        ("H3 RAG-3 minus closed book, thinking (3-seed mean)", H3),
        ("H4 retrieval effect (mean of RAG-1/3/5 minus closed), passage-trained No-labels minus Plain SFT, 3 seeds", H4)]
res = [test(d) for _, d in prim]; adj = holm([r[3] for r in res])
L += ["## 1. Primary family: H1 to H4 (Holm over 4)", "", "| hypothesis | estimate | 95% CI | p | n | Holm p |", "|---|---|---|---|---|---|"]
for (n, _), r, a in zip(prim, res, adj):
    L.append(f"| {n} | {r[0]:+.1f} | [{r[1]:+.1f}, {r[2]:+.1f}] | {r[3]:.4f} | {r[4]} | {a:.4f}{' *' if a < .05 else ''} |")
L += ["", "Variants (not in the Holm family, same data):", "", "| variant | estimate | 95% CI | p | n |", "|---|---|---|---|---|"]
t = test(H1b); L.append(f"| H1 with the mean of the two greedy runs as baseline | {t[0]:+.1f} | [{t[1]:+.1f}, {t[2]:+.1f}] | {t[3]:.4f} | {t[4]} |")
t2b = test(H2b); L.append(f"| **H2 with the average of the two greedy runs as baseline (stored run and repeat)** | {t2b[0]:+.1f} | [{t2b[1]:+.1f}, {t2b[2]:+.1f}] | {t2b[3]:.4f} | {t2b[4]} |")
t = test(diff(G["rag_k3"][1], G["closed_book"][1])); L.append(f"| H2 with the repeat greedy run only | {t[0]:+.1f} | [{t[1]:+.1f}, {t[2]:+.1f}] | {t[3]:.4f} | {t[4]} |")
t = test(H4_3); L.append(f"| H4 restricted to RAG-3 (No-labels minus Plain SFT) | {t[0]:+.1f} | [{t[1]:+.1f}, {t[2]:+.1f}] | {t[3]:.4f} | {t[4]} |")
PLOURS = [eff(v2, "qwen3-ncert-method-grounded"), eff(s7, "qwen3-ncert-method-grounded-s7"), eff(s13, "qwen3-ncert-method-grounded-s13")]
t = test({q: avg(PLOURS)[q] - avg(PL)[q] for q in Q}); L.append(f"| H4 with 'Ours' (method-grounded) instead of No-labels, RAG-1/3/5 (also in section 3b, exploratory) | {t[0]:+.1f} | [{t[1]:+.1f}, {t[2]:+.1f}] | {t[3]:.4f} | {t[4]} |")
L += ["", "H4 uses the paper's definition (`paper_analyses.py`, analysis C). The brief says 'Passage SFT'; both the No-labels and the method-grounded readings are shown, the primary row uses No-labels (passages in training, no labels). The user can pick the other."]
L += ["", "Holm for the version of the family that uses the two-run H2:", ""]
res2 = [res[0], t2b, res[2], res[3]]; adj2 = holm([r[3] for r in res2])
L.append("| " + " | ".join(f"{n.split()[0]} p={r[3]:.4f} Holm={a:.4f}" for (n, _), r, a in zip(prim, res2, adj2)) + " |")

# ---------------- 2. secondary ----------------
L += ["", "## 2. Secondary family: S2 to S5 (Holm over 4)", ""]
sec = []
sec.append(("S2 thinking: neutral-prompt RAG-3 minus standard RAG-3 (seeds 42, 7, 13)", diff(avg(TH_NEUT), avg(D["rag_k3"]))))
sec.append(("S3 thinking: random 3 chunks minus closed book (seeds 42, 7, 13)", diff(avg(TH_R3), avg(D["closed_book"]))))
if CTX_READY:
    sec.append(("S4 sampled no thinking (7,168 tokens): random 3 chunks minus closed book (baseline C, seeds 42, 7, 13)", diff(avg(SNC["random3"]), avg(C["closed_book"]))))
    sec.append(("S5 sampled no thinking (7,168 tokens): neutral RAG-3 minus standard RAG-3 (baseline C, seeds 42, 7, 13)", diff(avg(SNC["neutral"]), avg(C["rag_k3"]))))
sres = [test(d) for _, d in sec]; sadj = holm([r[3] for r in sres]) if len(sec) == 4 else [None] * len(sec)
L += ["| test | estimate | 95% CI | p | n | Holm p (over 4) |", "|---|---|---|---|---|---|"]
for (n, _), r, a in zip(sec, sres, sadj):
    L.append(f"| {n} | {r[0]:+.1f} | [{r[1]:+.1f}, {r[2]:+.1f}] | {r[3]:.4f} | {r[4]} | {'pending (S4, S5 missing)' if a is None else f'{a:.4f}' + (' *' if a < .05 else '')} |")
if len(sec) < 4: L.append("\nHolm needs all four tests; S4 and S5 depend on the pending file.")
SEC = {n.split()[0]: r for (n, _), r in zip(sec, sres)}

# ---------------- 3. exploratory ----------------
L += ["", "## 3. Exploratory (no Holm, unadjusted)", "", "### 3a. Three seeds", "", "| comparison | estimate | 95% CI | p | n |", "|---|---|---|---|---|"]
EX = {}
def row(name, d):
    t = test(d); EX[name] = t; L.append(f"| {name} | {t[0]:+.1f} | [{t[1]:+.1f}, {t[2]:+.1f}] | {t[3]:.4f} | {t[4]} |")
row("thinking: neutral RAG-3 minus closed book (3 seeds)", diff(avg(TH_NEUT), avg(D["closed_book"])))
if CTX_READY:
    row("sampled no thinking (7,168): neutral RAG-3 minus closed book (3 seeds)", diff(avg(SNC["neutral"]), avg(C["closed_book"])))
row("thinking: standard RAG-3 minus closed book (= H3, for reference)", H3)
row("sampled no thinking (7,168): standard RAG-3 minus closed book (condition C, 3 seeds)", diff(avg(C["rag_k3"]), avg(C["closed_book"])))
L += ["", "### 3b. Seed 42 only (thinking)", "", "| comparison | estimate | 95% CI | p | n |", "|---|---|---|---|---|"]
cb42 = D["closed_book"][0]
row("oracle minus closed book", diff(TH_OR, cb42))
KIND = {r["question_id"]: r["gold_evidence_kind"] for r in csv.DictReader(open("benchmark/benchmark_ch1_14_210q_experiment_FINAL_V7.csv", encoding="utf-8-sig"))}
mp = sorted(q for q in Q if KIND.get(q) == "method_passage")
row(f"oracle minus closed book, method-passage questions only (n={len(mp)}; gold_evidence_kind from V7)", diff(TH_OR, cb42, mp))
row("H4 variant (exploratory, not in any Holm family): method-grounded 'Ours' minus Plain SFT retrieval effect, RAG-1/3/5, 3 seeds", {q: avg(PLOURS)[q] - avg(PL)[q] for q in Q})
for name, S in (("distractor", TH_DI), ("oracle + distractor", TH_OD)):
    qs = sorted(S); row(f"{name} minus closed book (same {len(qs)} questions)", diff(S, cb42, qs))
row("one random chunk minus closed book", diff(TH_R1[0], cb42))
row("random 3 chunks minus one random chunk", diff(TH_R3[0], TH_R1[0]))
row("random 3 chunks minus closed book (seed 42 alone)", diff(TH_R3[0], cb42))
L += ["", "### 3c. Seed-42 no-thinking context rows are GREEDY (not sampled); baselines are the greedy closed book / RAG-3", "",
      "| comparison (greedy) | estimate | 95% CI | p | n |", "|---|---|---|---|---|"]
row("greedy: random 3 chunks minus greedy closed book (stored run)", diff(GR_CTX["random3"][0], G["closed_book"][0]))
row("greedy: one random chunk minus greedy closed book (stored run)", diff(GR_R1, G["closed_book"][0]))
row("greedy: neutral RAG-3 minus greedy closed book (stored run)", diff(GR_CTX["neutral"][0], G["closed_book"][0]))
row("greedy: neutral RAG-3 minus standard RAG-3 (stored run)", diff(GR_CTX["neutral"][0], G["rag_k3"][0]))
L += ["", "The no-thinking rows for seeds 7 and 13 in `eval_rev_context_s7_13.csv` are **greedy repeats, not seeds**; they are excluded from S4 and S5. Their agreement with seed 42 (a noise-floor check):", "",
      "| cell | seed 42 | seed-7 repeat | seed-13 repeat |", "|---|---|---|---|"]
for n, ds in GR_CTX.items(): L.append(f"| greedy {n} | {acc(ds[0]):.1f} | {acc(ds[1]):.1f} | {acc(ds[2]):.1f} |")

# ---------------- 4. forcing ----------------
L += ["", "## 4. Forced answer budgets (closed book, thinking model, seed 42, num_ctx 10240)", "",
      "**Each budget is a separate sampled run, not a truncation of one longer run.** The 7,168 point is the existing unforced run D (seed 42). Forced = the thinking cap was reached and `</think>` was inserted.", "",
      "| budget | n | accuracy | forced | accuracy, forced | accuracy, unforced | ctx_overflow rows | errors |", "|---|---|---|---|---|---|---|---|"]
for bgt in ("1024", "2048", "4096"):
    rs = [r for r in frc if r["budget"] == bgt]; f = [r for r in rs if r["forced"] == "yes"]; u = [r for r in rs if r["forced"] != "yes"]
    a = lambda x: f"{100 * sum(r['_c'] for r in x) / len(x):.1f}" if x else "n/a"
    L.append(f"| {bgt} | {len(rs)} | {a(rs)} | {len(f)} ({100 * len(f) / len(rs):.0f}%) | {a(f)} (n={len(f)}) | {a(u)} (n={len(u)}) | {sum(r['ctx_overflow'] == 'yes' for r in rs)} | {sum(r['model_response'].startswith('[ERROR]') for r in rs)} |")
d7 = sel(t42, THK, "closed_book", "think"); unf = [r for r in d7 if str(r.get("thinking_finished", "")).lower() in ("no", "false", "0")]
L.append(f"| 7168 (D, unforced; seed 42) | {len(d7)} | {100 * sum(r['_c'] for r in d7) / len(d7):.1f} | {len(unf)} thinking not finished | n/a | n/a | n/a | n/a |")
L += ["", "Accuracy by budget with the Wilson interval is in the table above only as point values; differences between neighbouring budgets (seed 42, same questions, separate sampled runs, exploratory):", "",
      "| comparison | estimate | 95% CI | p | n |", "|---|---|---|---|---|"]
fd = {b: sc([r for r in frc if r["budget"] == b]) for b in ("1024", "2048", "4096")}
row("forced 2048 minus forced 1024", diff(fd["2048"], fd["1024"])); row("forced 4096 minus forced 2048", diff(fd["4096"], fd["2048"]))
row("unforced 7168 (D, seed 42) minus forced 4096", diff(cb42, fd["4096"]))

# ---------------- 5. four-way ----------------
L += ["", "## 5. Four-way table: A greedy (two runs), B sampled 1,024 (seed 42), C sampled 7,168 (3 seeds), D thinking 7,168 (3 seeds)", "",
      "| condition | A greedy, stored | A' greedy, repeat | B sampled 1,024, s42 | C seed 42 | C seed 7 | C seed 13 | C mean (SD) | D seed 42 | D seed 7 | D seed 13 | D mean (SD) |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
for c, nm in (("closed_book", "closed book"), ("rag_k3", "RAG-3")):
    cs = [acc(d) for d in C[c]]; ds = [acc(d) for d in D[c]]
    L.append(f"| {nm} | {acc(G[c][0]):.1f} | {acc(G[c][1]):.1f} | {acc(B[c]):.1f} | " + " | ".join(f"{x:.1f}" for x in cs) + f" | {statistics.mean(cs):.1f} ({statistics.stdev(cs):.1f}) | " + " | ".join(f"{x:.1f}" for x in ds) + f" | {statistics.mean(ds):.1f} ({statistics.stdev(ds):.1f}) |")
L += ["", "Paired differences (exploratory, same questions):", "", "| difference | estimate | 95% CI | p | n |", "|---|---|---|---|---|"]
for c, nm in (("closed_book", "closed book"), ("rag_k3", "RAG-3")):
    row(f"{nm}: C (3-seed mean) minus B (seed 42)", diff(avg(C[c]), B[c])); row(f"{nm}: C seed 42 minus B seed 42 (same seed)", diff(C[c][0], B[c]))
    row(f"{nm}: D (3-seed mean) minus C (3-seed mean)", diff(avg(D[c]), avg(C[c]))); row(f"{nm}: B (seed 42) minus A (stored greedy)", diff(B[c], G[c][0]))
# transitions
L += ["", "### Transition tables, RAG (or other) versus closed book, pooled over the runs listed (counts of question-runs)", "",
      "| comparison | correct to wrong | wrong to correct | stay correct | stay wrong | net |", "|---|---|---|---|---|---|"]
def trans(name, pairs):
    cw = wc = cc = ww = 0
    for a, b in pairs:   # a = baseline (closed), b = test condition
        for q in a:
            x, y = a[q], b[q]
            cw += x and not y; wc += (not x) and y; cc += x and y; ww += (not x) and (not y)
    L.append(f"| {name} | {cw} | {wc} | {cc} | {ww} | {wc - cw:+d} |")
trans("A greedy stored: RAG-3 vs closed", [(G["closed_book"][0], G["rag_k3"][0])]); trans("A' greedy repeat: RAG-3 vs closed", [(G["closed_book"][1], G["rag_k3"][1])])
trans("B sampled 1,024 s42: RAG-3 vs closed", [(B["closed_book"], B["rag_k3"])])
trans("C sampled 7,168 (3 seeds pooled): RAG-3 vs closed", list(zip(C["closed_book"], C["rag_k3"])))
trans("D thinking (3 seeds pooled): RAG-3 vs closed", list(zip(D["closed_book"], D["rag_k3"])))
trans("D thinking: neutral RAG-3 vs closed (3 seeds pooled)", list(zip(D["closed_book"], TH_NEUT)))
trans("D thinking: random 3 chunks vs closed (3 seeds pooled)", list(zip(D["closed_book"], TH_R3)))
trans("D thinking: neutral vs standard RAG-3 (baseline = standard)", list(zip(D["rag_k3"], TH_NEUT)))
if CTX_READY:
    trans("C-type sampled no thinking: neutral RAG-3 vs closed (3 seeds pooled)", list(zip(C["closed_book"], SNC["neutral"])))
    trans("C-type sampled no thinking: random 3 chunks vs closed (3 seeds pooled)", list(zip(C["closed_book"], SNC["random3"])))
    trans("C-type sampled no thinking: neutral vs standard RAG-3 (baseline = standard)", list(zip(C["rag_k3"], SNC["neutral"])))
# degenerate counts
L += ["", "### Unfinished or degenerate answers (rows, pooled over seeds)", "",
      "A row is counted if it has no `Final answer:` line, if the generation hit its token limit (`done_reason` = length), or if (thinking) the thinking did not finish.", "",
      "| condition | rows | no final answer | hit token limit | thinking unfinished |", "|---|---|---|---|---|"]
def degen(name, rows):
    if not rows: return
    nf = sum(not re.search(r"final answer\s*[:\-]", r["model_response"] or "", re.I) for r in rows)
    ln = sum(str(r.get("done_reason", "")).lower() == "length" for r in rows)
    un = sum(str(r.get("thinking_finished", "")).lower() in ("no", "false", "0") for r in rows)
    L.append(f"| {name} | {len(rows)} | {nf} | {ln} | {un if rows[0].get('mode', '').startswith('think') else 'n/a'} |")
degen("A greedy stored, closed", sel(v2, BASE, "closed_book")); degen("A greedy stored, RAG-3", sel(v2, BASE, "rag_k3"))
degen("A' greedy repeat, closed", sel(gr, BASE, "closed_book")); degen("A' greedy repeat, RAG-3", sel(gr, BASE, "rag_k3"))
degen("B sampled 1,024 s42, closed", sel(samp, BASE, "closed_book")); degen("B sampled 1,024 s42, RAG-3", sel(samp, BASE, "rag_k3"))
degen("C sampled 7,168, closed", sel(bud42, BASE, "closed_book") + sel(bud713, BASE, "closed_book")); degen("C sampled 7,168, RAG-3", sel(bud42, BASE, "rag_k3") + sel(bud713, BASE, "rag_k3"))
degen("D thinking, closed", sel(t42, THK, "closed_book", "think") + sel(t7c, None, "closed_book") + sel(t13c, None, "closed_book"))
degen("D thinking, RAG-3", sel(t42, THK, "rag_k3", "think") + sel(t7r, None, "rag_k3") + sel(t13r, None, "rag_k3"))
for nm, cond, var in (("thinking neutral RAG-3", "rag_k3", "neutral"), ("thinking random 3 chunks", "random_irrelevant_3", "standard")):
    degen(nm, sel(ctx42, THK, cond, "think", 42, var) + sel(ctx713, THK, cond, "think", None, var))
if CTX_READY:
    degen("sampled no thinking, neutral RAG-3 (CTX)", sel(ctxs, BASE, "rag_k3")); degen("sampled no thinking, random 3 chunks (CTX)", sel(ctxs, BASE, "random_irrelevant_3"))
for b in ("1024", "2048", "4096"): degen(f"forced budget {b}", [r for r in frc if r["budget"] == b])

# ---------------- 6. checks ----------------
L += ["", "## 6. Design checks", ""]
chunk = collections.defaultdict(set)
for rows in (ctx42, ctx713, ctxs):
    for r in rows or []:
        if r["condition"].startswith("random_irrelevant"):
            chunk[(r["condition"], r["question_id"])].add(r["retrieved_chunk_ids"])
bad = [k for k, v in chunk.items() if len(v) > 1]
L.append(f"* Random-chunk consistency: {len(chunk)} (condition, question) cells, drawn from different seeds and modes; cells with more than one distinct chunk set: **{len(bad)}**" + (f" ({bad[:3]})" if bad else " (the chunk is the same for every seed and mode)") + ".")
allrows = [r for rows in (v2, gr, samp, bud42, bud713, t42, t7c, t13c, t7r, t13r, ctx42, ctx713, ctxs, frc) if rows for r in rows]
OV = [(r["question_id"], r["model"], r["condition"], r.get("seed"), r.get("prompt_variant"), r.get("prompt_tokens"), r.get("num_ctx"), r.get("output_tokens"), r["_lab"]) for r in allrows if r.get("ctx_overflow") == "yes"]
L.append("* Rows flagged `ctx_overflow`: " + (str(OV) + ". These are rows where prompt tokens + 7,168 output tokens exceed num_ctx 8192 (prompt 1,220 tokens): the answer was cut at the context limit, the row is also an unfinished-thinking row. It stays in the data (dropping it would be a post-hoc choice) and is counted as a generation failure; effect on any estimate is at most 1 question-run." if OV else "none."))
L.append("* B (sampled, 1,024 tokens, seed 42) and C seed 42 (sampled, 7,168 tokens, seed 42) share the sampling seed, so their answers are identical unless a generation exceeds 1,024 tokens; B-versus-C seed-42 differences are therefore near zero by construction and the C minus B comparison on the 3-seed mean is the informative one.")
L.append(f"* `ctx_overflow` = yes in {sum(r.get('ctx_overflow') == 'yes' for r in allrows)} of the rows that carry the column; rows with `[ERROR]` responses: {sum((r['model_response'] or '').startswith('[ERROR]') for r in allrows)}.")
L.append("* Neutral prompt, exact text. Old item 2: \"2. Use the supplied textbook context when it is available.\" New item 2: \"2. The textbook passages below were found by an automatic search and may not be relevant. Use them only if they help.\" Old item 4: \"4. If the supplied context is insufficient, say so, then answer as best you can.\" New item 4: \"4. If the passages are not useful, ignore them and solve the question yourself.\"")
L.append("* Seed-42 no-thinking context rows and the seed-7/13 no-thinking rows in `eval_rev_context_s7_13.csv` are greedy. They are not used in S4 or S5.")

# ---------------- 7. outcome rules ----------------
L += ["", "## 7. The pre-written outcome rules (reported only; no interpretation beyond the written rules)", ""]
def ci_ex(t): return "excludes zero" if (t[1] > 0 or t[2] < 0) else "includes zero"
s2 = SEC.get("S2"); s3 = SEC.get("S3"); s4 = SEC.get("S4"); s5 = SEC.get("S5")
L.append("**Rule 1 (neutral prompt):** 'if S2 and S5 show a much smaller harm with the neutral prompt (CI excludes zero), the headline says the harm depends partly on the prompt'.")
L.append(f"* S2 (thinking, neutral minus standard): {s2[0]:+.1f} [{s2[1]:+.1f}, {s2[2]:+.1f}], CI {ci_ex(s2)}. Reference harm H3 (standard RAG-3 minus closed): {res[2][0]:+.1f}.")
if s5: L.append(f"* S5 (sampled no thinking, neutral minus standard): {s5[0]:+.1f} [{s5[1]:+.1f}, {s5[2]:+.1f}], CI {ci_ex(s5)}. Reference harm (C, standard RAG-3 minus closed): {EX['sampled no thinking (7,168): standard RAG-3 minus closed book (condition C, 3 seeds)'][0]:+.1f}.")
else: L.append("* S5: pending.")
L.append("* Whether 'much smaller' is met is the reader's call on these numbers; the script does not decide it.")
L.append("")
L.append("**Rule 2 (random chunk):** 'if S3 and S4 show a random chunk lowers accuracy as much as the retrieved chunk, the paper says added text rather than retrieval quality is the cause; otherwise keep the wording and add the controls'.")
L.append(f"* S3 (thinking, random 3 chunks minus closed): {s3[0]:+.1f} [{s3[1]:+.1f}, {s3[2]:+.1f}], CI {ci_ex(s3)}. Reference: H3 (RAG-3 minus closed) {res[2][0]:+.1f}.")
if s4: L.append(f"* S4 (sampled no thinking, random 3 chunks minus closed): {s4[0]:+.1f} [{s4[1]:+.1f}, {s4[2]:+.1f}], CI {ci_ex(s4)}. Reference: C RAG-3 minus closed {EX['sampled no thinking (7,168): standard RAG-3 minus closed book (condition C, 3 seeds)'][0]:+.1f}.")
else: L.append("* S4: pending.")
open(args.out, "w", encoding="utf-8").write("\n".join(L))
print(f"wrote {args.out} ({len(L)} lines); missing labels: {dict(MISSING) or 'none'}; ctx ready: {CTX_READY}")
