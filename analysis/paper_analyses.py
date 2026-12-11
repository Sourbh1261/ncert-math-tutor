"""
All the no-GPU tests for the paper, from the hand-graded CSVs you already have.

Writes everything into paper_tests/:
  T0_main_results.txt           accuracy table (all models x conditions) + 95% Wilson CIs
  T3_method_identification.txt  does Ours name the right method / mark passages correctly?
  T3_method_identification.csv  one row per Ours answer, with the parsed method + checks
  T4_significance_holm.txt      McNemar tests with Holm correction, per comparison family
  T5_error_analysis_sheet.csv   50 wrong answers of Ours to categorise by hand
  T6_retrieval_quality.txt      how often retrieval finds the gold passage (Hit@k)
  T2_grading_sheet_BLIND.csv    100 answers for a second person to grade (labels hidden)
  T2_grading_key.csv            the hidden labels (do NOT give this to the grader)
  T2_distractor_label_sheet.csv 84 distractors for a second person to label (labels hidden)
  T2_distractor_label_key.csv   the original labels (do NOT give this to the grader)
After the second person fills the two sheets, run:  python agreement.py

Usage (from ncert_pilot/):
    python paper_analyses.py
    python paper_analyses.py --results-dir results_v2
Needs: the three *_annotated.csv files, the V5 experiment benchmark, create_training_data.py.
If eval_v2_seed7_annotated.csv / eval_v2_seed13_annotated.csv are in the results folder they are
included automatically, and T7_seeds.txt gives mean +- SD over the three training seeds (42, 7, 13)
and T8_pooled_seeds.txt the retrieval tests pooled over seeds;
T9_question_level_tests.txt repeats the key tests with the question as the unit (use these in the paper).
"""
import argparse
import csv
import math
import os
import random
import re
from collections import Counter, defaultdict

try:
    from create_training_data import EXERCISE_METHOD
except Exception:  # file missing or its imports (chromadb, common) unavailable: use this copy
    EXERCISE_METHOD = {'1.1': 'Prime Factorisation and HCF/LCM properties', '1.2': "Euclid's Division Lemma and Fundamental Theorem of Arithmetic", '1.3': 'HCF and LCM computation by prime factorisation', '1.4': 'Irrationality proofs using contradiction and decimal expansions', '2.1': 'Relationship between zeroes and coefficients of a polynomial', '2.2': 'Division algorithm and properties of polynomial zeroes', '2.3': 'Finding zeroes by factorisation and verifying zero-coefficient relations', '2.4': 'Constructing polynomials from zeroes and polynomial long division', '3.1': 'Consistency and graphical interpretation of pair of linear equations', '3.2': 'Conditions for consistency (a1/a2, b1/b2, c1/c2 ratios)', '3.3': 'Solving linear equation pairs by substitution or elimination', '3.4': 'Cross-multiplication method and word problems on linear equations', '4.1': 'Identifying quadratic equations and discriminant analysis', '4.2': 'Nature of roots using discriminant (b²-4ac)', '4.3': 'Solving quadratic equations by factorisation and quadratic formula', '4.4': 'Word problems reducible to quadratic equations', '5.1': 'Identifying APs and using nth term formula aₙ = a + (n-1)d', '5.2': 'Properties of arithmetic progressions and common difference', '5.3': 'Sum of n terms formula Sₙ = n/2[2a + (n-1)d]', '5.4': 'Word problems on arithmetic progressions', '6.1': 'Basic Proportionality Theorem (Thales) and similarity criteria', '6.2': 'Properties of similar triangles and ratio of areas', '6.3': 'Pythagoras theorem and its converse', '6.4': 'Applications of similarity and Pythagoras theorem', '7.1': 'Distance formula and section formula', '7.2': 'Properties of geometric figures using coordinate geometry', '7.3': 'Area of triangle using coordinate formula', '7.4': 'Applications of distance, section, and area formulas', '8.1': 'Trigonometric ratios and standard angle values', '8.2': 'Trigonometric identities (sin²θ + cos²θ = 1, etc.)', '8.3': 'Heights and distances using trigonometric ratios', '8.4': 'Applications of trigonometry to real-world problems', '10.1': 'Tangent properties (perpendicular to radius, equal tangents from external point)', '10.2': 'Properties of tangents and secants to a circle', '10.3': 'Tangent-radius perpendicularity and angle relationships', '10.4': 'Construction and proof problems involving tangents', '11.1': 'Area and perimeter of sectors and segments of a circle', '11.2': 'Areas of combinations of plane figures involving circles', '11.3': 'Area of segment and combined regions', '11.4': 'Complex area computation with sectors, segments, and triangles', '12.1': 'Surface area and volume of basic and combined solids', '12.2': 'Volume and surface area of solids formed by combination', '12.3': 'Conversion of one solid into another (melting/recasting)', '12.4': 'Frustum of a cone and complex solid problems', '13.1': 'Mean, median, mode of grouped data and basic probability', '13.2': 'Conceptual understanding of probability and equally likely outcomes', '13.3': 'Computing mean/median/mode and probability calculations', '13.4': 'Cumulative frequency, ogives, and advanced statistics problems'}

CONDS = ["closed_book", "rag_k1", "rag_k3", "rag_k5", "oracle", "distractor", "oracle_plus_distractor"]
SH = {"closed_book": "Closed", "rag_k1": "RAG-1", "rag_k3": "RAG-3", "rag_k5": "RAG-5",
      "oracle": "Oracle", "distractor": "Distr", "oracle_plus_distractor": "Orc+Dis"}
NAME = {"qwen3-ncert-base": "Base", "qwen3-ncert-plain-sft": "Plain SFT", "qwen3-ncert-raft": "RAFT",
        "qwen3-ncert-con": "CoN", "qwen3-ncert-trust-align": "Trust-Align",
        "qwen3-ncert-method-nolabels": "No-labels",
        "qwen3-ncert-method-grounded-s7": "Ours (seed 7)",
        "qwen3-ncert-method-nolabels-s7": "No-labels (seed 7)",
        "qwen3-ncert-method-grounded-s13": "Ours (seed 13)",
        "qwen3-ncert-method-nolabels-s13": "No-labels (seed 13)",
        "qwen3-ncert-plain-sft-s7": "Plain SFT (seed 7)",
        "qwen3-ncert-plain-sft-s13": "Plain SFT (seed 13)",
        "llama32-3b-ncert-base": "Llama Base", "llama32-3b-ncert-plain-sft": "Llama Plain SFT",
        "llama32-3b-ncert-method-nolabels": "Llama No-labels",
        "qwen3-ncert-plain-sft-4ep-s42": "Plain SFT 4ep", "qwen3-ncert-plain-sft-4ep-s7": "Plain SFT 4ep (seed 7)",
        "qwen3-ncert-plain-sft-4ep-s13": "Plain SFT 4ep (seed 13)"}
ORDER = ["Base", "Plain SFT", "RAFT", "CoN", "Trust-Align", "No-labels", "Ours", "Ours-3ep",
         "No-labels (seed 7)", "Ours (seed 7)", "No-labels (seed 13)", "Ours (seed 13)",
         "Plain SFT (seed 7)", "Plain SFT (seed 13)", "Llama Base", "Llama Plain SFT", "Llama No-labels",
         "Plain SFT 4ep", "Plain SFT 4ep (seed 7)", "Plain SFT 4ep (seed 13)"]


def read(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def mcnemar(b, c):
    n = b + c
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)


def wilson(k, n, z=1.96):
    if n == 0:
        return (0, 0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * (c - h), 100 * (c + h)


def holm(pvals):
    """pvals: list of (label, p). Returns list of (label, p, p_holm)."""
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i][1])
    adj = [0.0] * m
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (m - rank) * pvals[i][1]))
        adj[i] = running
    return [(pvals[i][0], pvals[i][1], adj[i]) for i in range(m)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results-dir", default="results_v2")
    ap.add_argument("--benchmark", default=os.path.join("benchmark", "benchmark_ch1_14_210q_experiment_FINAL_V5.csv"))
    ap.add_argument("--out", default="paper_tests")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    R = lambda f: os.path.join(args.results_dir, f)
    bench = {r["question_id"]: r for r in read(args.benchmark)}

    # ---------- load all graded runs ----------
    idx, rows_by_model = {}, defaultdict(list)
    sources = [("eval_v2_annotated.csv", "v2"), ("eval_v2_1ep_annotated.csv", "1ep"),
               ("eval_v2_baselines_annotated.csv", "b"), ("eval_v2_seed7_annotated.csv", "s7"),
               ("eval_v2_seed13_annotated.csv", "s13"),
               ("eval_v2_seed7_plainsft_annotated.csv", "s7p"), ("eval_v2_seed13_plainsft_annotated.csv", "s13p"),
               ("eval_llama_3b_seed42_annotated.csv", "l3"),
               ("eval_v2_seed42_plainsft_4ep_annotated.csv", "p4a"), ("eval_v2_seed7_plainsft_4ep_annotated.csv", "p4b"),
               ("eval_v2_seed13_plainsft_4ep_annotated.csv", "p4c")]
    for fname, tag in sources:
        if not os.path.exists(R(fname)):
            if tag in ("v2", "1ep", "b"):
                raise SystemExit(f"Missing {R(fname)}")
            continue
        for r in read(R(fname)):
            m = r["model"]
            if m == "qwen3-ncert-method-grounded":
                name = "Ours-3ep" if tag == "v2" else "Ours"
            else:
                name = NAME[m]
            if not r.get("correctness_manual"):
                raise SystemExit(f"{fname}: row without correctness_manual ({r['run_id']})")
            idx[(name, r["question_id"], r["condition"])] = r
            rows_by_model[name].append(r)
    models = [m for m in ORDER if m in rows_by_model]
    cor = lambda m, q, c: idx[(m, q, c)]["correctness_manual"] == "correct"

    def qs(cond, sub=None):
        out = [q for q in bench if cond not in ("distractor", "oracle_plus_distractor")
               or bench[q]["distractor_eligible"] == "True"]
        return [q for q in out if sub is None or sub(q)]

    # ---------- T0 main table ----------
    L = []
    for title, sub in [("All 210 questions", None),
                       ("41 questions with a same-chapter wrong-method distractor",
                        lambda q: bench[q]["distractor_type"] == "related_but_wrong_method"),
                       ("Excluding 11 proof questions", lambda q: bench[q]["question_type"] != "proof")]:
        L.append(f"\n=== Strict accuracy %  [95% Wilson CI] — {title} ===")
        L.append(f"{'Model':<20}" + "".join(f"{SH[c]:>18}" for c in CONDS))
        for m in models:
            cells = []
            for c in CONDS:
                qq = qs(c, sub)
                k = sum(cor(m, q, c) for q in qq)
                lo, hi = wilson(k, len(qq))
                cells.append(f"{100 * k / len(qq):5.1f} [{lo:2.0f}-{hi:3.0f}]")
            L.append(f"{m:<20}" + "".join(f"{x:>18}" for x in cells))
        L.append("n: " + ", ".join(f"{SH[c]}={len(qs(c, sub))}" for c in CONDS))
    open(os.path.join(args.out, "T0_main_results.txt"), "w", encoding="utf-8").write("\n".join(L))

    # ---------- T7 seed robustness (mean +- SD over training seeds) ----------
    def acc(m, c, sub=None):
        qq = qs(c, sub)
        return 100 * sum(cor(m, q, c) for q in qq) / len(qq)

    wm = lambda q: bench[q]["distractor_type"] == "related_but_wrong_method"
    L = ["Strict accuracy % per training seed, and mean +- SD (sample SD) over the seeds available.",
         "Seed 42 = the main run (Ours = 1-epoch method_grounded, No-labels = method_nolabels).",
         "RAG mean = mean of RAG-1/3/5. WM-41 = Orc+Dis on the 41 wrong-method questions.\n"]
    cols = CONDS + ["RAG mean", "WM-41"]
    hdr = f"{'Model':<22}" + "".join(f"{(SH.get(c, c)):>12}" for c in cols)
    for base_name in ["Ours", "No-labels", "Plain SFT"]:
        seeds = [(s, n) for s, n in [("42", base_name), ("7", f"{base_name} (seed 7)"),
                                     ("13", f"{base_name} (seed 13)")] if n in rows_by_model]
        L.append(f"=== {base_name} ===")
        L.append(hdr)
        vals = []
        for s, n in seeds:
            v = [acc(n, c) for c in CONDS]
            v += [sum(acc(n, c) for c in ("rag_k1", "rag_k3", "rag_k5")) / 3,
                  acc(n, "oracle_plus_distractor", wm)]
            vals.append(v)
            L.append(f"{'seed ' + s:<22}" + "".join(f"{x:>12.1f}" for x in v))
        if len(vals) > 1:
            k = len(vals)
            mu = [sum(col) / k for col in zip(*vals)]
            sd = [math.sqrt(sum((x - m_) ** 2 for x in col) / (k - 1)) for col, m_ in zip(zip(*vals), mu)]
            L.append(f"{'mean +- SD':<22}" + "".join(f"{f'{a:.1f}+-{b:.1f}':>12}" for a, b in zip(mu, sd)))
        L.append("")
    # Base reference row
    if "Base" in rows_by_model:
        v = [acc("Base", c) for c in CONDS] + [sum(acc("Base", c) for c in ("rag_k1", "rag_k3", "rag_k5")) / 3,
                                              acc("Base", "oracle_plus_distractor", wm)]
        L.append(f"{'Base (reference)':<22}" + "".join(f"{x:>12.1f}" for x in v))
    # pairwise McNemar between seeds, pooled over all conditions
    L.append("\nSeed-vs-seed McNemar, pooled over 7 conditions (b/c = only first / only second correct):")
    for base_name in ["Ours", "No-labels", "Plain SFT"]:
        names = [n for n in [base_name, f"{base_name} (seed 7)", f"{base_name} (seed 13)"] if n in rows_by_model]
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                b = c_ = 0
                for c in CONDS:
                    for q in qs(c):
                        b += cor(names[i], q, c) and not cor(names[j], q, c)
                        c_ += cor(names[j], q, c) and not cor(names[i], q, c)
                L.append(f"  {names[i] + ' vs ' + names[j]:<45} {b:>4}/{c_:<4} p={mcnemar(b, c_):.4f}")
    open(os.path.join(args.out, "T7_seeds.txt"), "w", encoding="utf-8").write("\n".join(L))

    # ---------- T8 pooled over three seeds: does retrieval hurt? ----------
    fam = {f: [n for n in [f, f"{f} (seed 7)", f"{f} (seed 13)"] if n in rows_by_model]
           for f in ["Plain SFT", "No-labels", "Ours"]}
    L = ["Pooled over all available training seeds (each model x question counted once per seed).",
         "McNemar exact test; lost = right closed-book but wrong with retrieval.\n",
         "=== A. Closed book -> RAG, within each training style ==="]
    for f, ms in fam.items():
        for c in ["rag_k1", "rag_k3", "rag_k5"]:
            lost = sum(cor(m, q, "closed_book") and not cor(m, q, c) for m in ms for q in qs(c))
            gain = sum(cor(m, q, c) and not cor(m, q, "closed_book") for m in ms for q in qs(c))
            L.append(f"  {f + ' (' + str(len(ms)) + ' seeds)':<24} {SH[c]:<6} lost {lost:>4}  gained {gain:>4}  "
                     f"p={mcnemar(lost, gain):.5f}")
    L.append("\n=== B. No-labels vs Plain SFT, same seed paired (passages in training vs not) ===")
    pairs = list(zip(fam["No-labels"], fam["Plain SFT"]))
    for label, conds in [("Closed book", ["closed_book"]), ("RAG-1/3/5 pooled", ["rag_k1", "rag_k3", "rag_k5"]),
                         ("Distractor", ["distractor"]), ("Oracle", ["oracle"])]:
        b = c_ = 0
        for a, pl in pairs:
            for c in conds:
                for q in qs(c):
                    b += cor(a, q, c) and not cor(pl, q, c)
                    c_ += cor(pl, q, c) and not cor(a, q, c)
        L.append(f"  {label:<20} No-labels only {b:>4}  Plain SFT only {c_:>4}  p={mcnemar(b, c_):.5f}")
    open(os.path.join(args.out, "T8_pooled_seeds.txt"), "w", encoding="utf-8").write("\n".join(L))

    # ---------- T9 question-level tests (unit = question) ----------
    # Pooling seeds in McNemar counts each question several times. Here each question is one
    # unit: seeds and conditions are summed within the question, then a sign-flip permutation
    # test and a bootstrap over questions give p-values and 95% CIs that respect that.
    rng = random.Random(12345)

    def qtest(d, denom, n_perm=10000, n_boot=5000):
        obs = sum(d)
        hits = sum(abs(sum(x if rng.random() < 0.5 else -x for x in d)) >= abs(obs) - 1e-12
                   for _ in range(n_perm))
        boots = sorted(100 * sum(d[rng.randrange(len(d))] for _ in d) / denom for _ in range(n_boot))
        return 100 * obs / denom, boots[int(0.025 * n_boot)], boots[int(0.975 * n_boot)], (hits + 1) / (n_perm + 1)

    seeds_of = lambda f: [n for n in [f, f"{f} (seed 7)", f"{f} (seed 13)"] if n in rows_by_model]
    allq = qs("closed_book")
    rag = ["rag_k1", "rag_k3", "rag_k5"]
    L = ["Question-level tests: the unit is the question (seeds and conditions summed within it).",
         "p = two-sided sign-flip permutation test (10,000 draws); CI = 95% bootstrap over questions (5,000).",
         "Effects in percentage points.\n", "=== A. Retrieval effect within a training style (RAG minus own closed book) ==="]
    for f in ["Base", "Plain SFT", "No-labels", "Ours"]:
        ms = seeds_of(f) if f != "Base" else ["Base"]
        if not ms:
            continue
        for label, conds in [("RAG-1", ["rag_k1"]), ("RAG-3", ["rag_k3"]), ("RAG-5", ["rag_k5"]), ("RAG-1/3/5", rag)]:
            d = [sum(cor(m, q, c) - cor(m, q, "closed_book") for m in ms for c in conds) for q in allq]
            e, lo, hi, p = qtest(d, len(allq) * len(ms) * len(conds))
            L.append(f"  {f + ' (' + str(len(ms)) + ' run' + ('s' if len(ms) > 1 else '') + ')':<22}{label:<10}{e:+6.1f}  [{lo:+5.1f}, {hi:+5.1f}]  p={p:.4f}")
    nl, ps = seeds_of("No-labels"), seeds_of("Plain SFT")
    if nl and len(nl) == len(ps):
        L.append("\n=== B. No-labels minus Plain SFT (passages in training vs not), same seeds paired ===")
        for label, conds, qq in [("Closed book", ["closed_book"], allq), ("RAG-1/3/5", rag, allq),
                                 ("Distractor", ["distractor"], qs("distractor")), ("Oracle", ["oracle"], allq)]:
            d = [sum(cor(a, q, c) - cor(b, q, c) for a, b in zip(nl, ps) for c in conds) for q in qq]
            e, lo, hi, p = qtest(d, len(qq) * len(nl) * len(conds))
            L.append(f"  {label:<14}{e:+6.1f}  [{lo:+5.1f}, {hi:+5.1f}]  p={p:.4f}  (n={len(qq)} questions)")
        d = [sum((sum(cor(a, q, c) for c in rag) / 3 - cor(a, q, "closed_book"))
                 - (sum(cor(b, q, c) for c in rag) / 3 - cor(b, q, "closed_book")) for a, b in zip(nl, ps)) for q in allq]
        e, lo, hi, p = qtest(d, len(allq) * len(nl))
        L.append(f"\n=== C. Difference in retrieval effect (No-labels minus Plain SFT) ===\n  {e:+6.1f}  [{lo:+5.1f}, {hi:+5.1f}]  p={p:.4f}")
        if "Base" in rows_by_model:
            L.append("\n=== D. Against the untrained model without retrieval (what a deployed tutor would get) ===")
            for label, c in [("No-labels closed book", "closed_book"), ("No-labels RAG-3", "rag_k3")]:
                d = [sum(cor(a, q, c) for a in nl) / len(nl) - cor("Base", q, "closed_book") for q in allq]
                e, lo, hi, p = qtest(d, len(allq))
                L.append(f"  {label + ' minus Base closed book':<40}{e:+6.1f}  [{lo:+5.1f}, {hi:+5.1f}]  p={p:.4f}")
    open(os.path.join(args.out, "T9_question_level_tests.txt"), "w", encoding="utf-8").write("\n".join(L))

    # ---------- T10 (needs the V7 benchmark): Oracle on real method passages; V7 proof labels ----------
    v7 = os.path.join(os.path.dirname(args.benchmark), "benchmark_ch1_14_210q_experiment_FINAL_V7.csv")
    if os.path.exists(v7):
        b7 = {r["question_id"]: r for r in read(v7)}
        mp = lambda q: b7[q].get("gold_evidence_kind") == "method_passage"
        notproof = lambda q: b7[q].get("question_type") != "proof"
        L = ["Uses gold_evidence_kind and question_type from the V7 benchmark (the runs used V5 text).\n",
             f"=== Oracle and Oracle+Distr on questions whose source context is a method passage ===",
             f"{'Model':<22}{'Closed':>8}{'Oracle':>8}{'change':>8}{'p':>8}{'Orc+Dis':>9}   n(oracle)={len(qs('oracle', mp))}, n(orc+dis)={len(qs('oracle_plus_distractor', mp))}"]
        for m in models:
            qq = qs("oracle", mp)
            a = 100 * sum(cor(m, q, "closed_book") for q in qq) / len(qq)
            o = 100 * sum(cor(m, q, "oracle") for q in qq) / len(qq)
            b_ = sum(cor(m, q, "oracle") and not cor(m, q, "closed_book") for q in qq)
            c_ = sum(cor(m, q, "closed_book") and not cor(m, q, "oracle") for q in qq)
            q2 = qs("oracle_plus_distractor", mp)
            od = 100 * sum(cor(m, q, "oracle_plus_distractor") for q in q2) / max(1, len(q2))
            L.append(f"{m:<22}{a:8.1f}{o:8.1f}{o - a:+8.1f}{mcnemar(b_, c_):8.3f}{od:9.1f}")
        L.append(f"\n=== Strict accuracy excluding the {sum(not notproof(q) for q in b7)} V7 proof questions ===")
        L.append(f"{'Model':<22}" + "".join(f"{SH[c]:>9}" for c in CONDS))
        for m in models:
            L.append(f"{m:<22}" + "".join(f"{100 * sum(cor(m, q, c) for q in qs(c, notproof)) / len(qs(c, notproof)):9.1f}" for c in CONDS))
        open(os.path.join(args.out, "T10_v7_subsets.txt"), "w", encoding="utf-8").write("\n".join(L))
    else:
        print(f"(T10 skipped: put {v7} next to the V5 benchmark to get the method-passage Oracle analysis)")

    # ---------- T11 RQ1 in depth: when does retrieval hurt? ----------
    L = ["RQ1 in depth. Accuracy = % of questions whose final answer is fully correct.",
         "Retriever quality is Recall@k = % of questions whose gold chunk is among the k retrieved chunks.\n"]
    rows_b = {(r["question_id"], r["condition"]): r for r in rows_by_model.get("Base", [])}
    if rows_b:
        L.append("=== A. Retriever Recall@k and Base accuracy split by whether the gold chunk was retrieved ===")
        L.append(f"{'k':<6}{'Recall@k':>10}{'acc | gold retrieved':>24}{'acc | gold missed':>20}{'closed-book acc, same questions (hit / miss)':>46}")
        for c in ["rag_k1", "rag_k3", "rag_k5"]:
            hit = [q for q in allq if rows_b[(q, c)]["gold_in_top_k"] == "yes"]
            miss = [q for q in allq if rows_b[(q, c)]["gold_in_top_k"] == "no"]
            n = len(hit) + len(miss)
            f = lambda qq, cc: 100 * sum(cor("Base", q, cc) for q in qq) / max(1, len(qq))
            L.append(f"{SH[c]:<6}{100 * len(hit) / n:9.1f}%{f(hit, c):17.1f} (n={len(hit)}){f(miss, c):13.1f} (n={len(miss)})"
                     f"{f(hit, 'closed_book'):26.1f} / {f(miss, 'closed_book'):.1f}")
        L.append("\n=== B. Base: questions lost / gained when retrieval is added (vs closed book) ===")
        for c in ["rag_k1", "rag_k3", "rag_k5", "oracle"]:
            lost = sum(cor("Base", q, "closed_book") and not cor("Base", q, c) for q in allq)
            gain = sum(cor("Base", q, c) and not cor("Base", q, "closed_book") for q in allq)
            L.append(f"  {SH[c]:<7} lost {lost:3d}  gained {gain:3d}  net {gain - lost:+d}")
        L.append("\n=== C. Base accuracy by chapter: closed book vs RAG-3 (15 questions each) ===")
        for ch in range(1, 15):
            qq = [q for q in allq if int(re.search(r"_CH(\d+)_", q).group(1)) == ch]
            a = sum(cor("Base", q, "closed_book") for q in qq); b = sum(cor("Base", q, "rag_k3") for q in qq)
            L.append(f"  Ch {ch:2d}  closed {a:2d}/15  RAG-3 {b:2d}/15  change {b - a:+d}")
        L.append("\n=== D. Base accuracy by question type: closed book vs RAG-3 ===")
        for t, n in Counter(bench[q]["question_type"] for q in allq).most_common():
            if n < 8:
                continue
            qq = [q for q in allq if bench[q]["question_type"] == t]
            a = 100 * sum(cor("Base", q, "closed_book") for q in qq) / n
            b = 100 * sum(cor("Base", q, "rag_k3") for q in qq) / n
            L.append(f"  {t:<26} n={n:3d}  closed {a:5.1f}  RAG-3 {b:5.1f}  change {b - a:+5.1f}")
    open(os.path.join(args.out, "T11_rq1_depth.txt"), "w", encoding="utf-8").write("\n".join(L))

    # ---------- T12 second model family: Llama-3.2-3B (q4_K_M, seed 42) ----------
    if "Llama Base" in rows_by_model:
        lm = [m for m in ["Llama Base", "Llama Plain SFT", "Llama No-labels",
         "Plain SFT 4ep", "Plain SFT 4ep (seed 7)", "Plain SFT 4ep (seed 13)"] if m in rows_by_model]
        L = ["Llama-3.2-3B-Instruct (all three served at q4_K_M; fine-tuned with the same data and settings, seed 42).",
             "Accuracy = % of questions whose final answer is fully correct.\n",
             f"{'Model':<18}" + "".join(f"{SH[c]:>18}" for c in CONDS)]
        for m in lm:
            cells = []
            for c in CONDS:
                qq = qs(c); k = sum(cor(m, q, c) for q in qq); lo, hi = wilson(k, len(qq))
                cells.append(f"{100 * k / len(qq):5.1f} [{lo:2.0f}-{hi:3.0f}]")
            L.append(f"{m:<18}" + "".join(f"{x:>18}" for x in cells))
        L.append("\n=== Retrieval effect (RAG minus own closed book), question-level ===")
        for m in lm:
            for label, conds in [("RAG-1", ["rag_k1"]), ("RAG-3", ["rag_k3"]), ("RAG-5", ["rag_k5"]), ("RAG-1/3/5", rag)]:
                d = [sum(cor(m, q, c) - cor(m, q, "closed_book") for c in conds) for q in allq]
                e, lo, hi, p = qtest(d, len(allq) * len(conds))
                L.append(f"  {m:<18}{label:<10}{e:+6.1f}  [{lo:+5.1f}, {hi:+5.1f}]  p={p:.4f}")
        if "Llama Plain SFT" in rows_by_model and "Llama No-labels" in rows_by_model:
            a, b = "Llama No-labels", "Llama Plain SFT"
            L.append("\n=== Llama No-labels minus Llama Plain SFT ===")
            for label, conds, qq in [("Closed book", ["closed_book"], allq), ("RAG-1/3/5", rag, allq),
                                     ("Distractor", ["distractor"], qs("distractor")), ("Oracle", ["oracle"], allq)]:
                d = [sum(cor(a, q, c) - cor(b, q, c) for c in conds) for q in qq]
                e, lo, hi, p = qtest(d, len(qq) * len(conds))
                L.append(f"  {label:<14}{e:+6.1f}  [{lo:+5.1f}, {hi:+5.1f}]  p={p:.4f}")
            d = [(sum(cor(a, q, c) for c in rag) / 3 - cor(a, q, "closed_book")) - (sum(cor(b, q, c) for c in rag) / 3 - cor(b, q, "closed_book")) for q in allq]
            e, lo, hi, p = qtest(d, len(allq))
            L.append(f"  Difference in retrieval effect  {e:+6.1f}  [{lo:+5.1f}, {hi:+5.1f}]  p={p:.4f}")
        L.append("\n=== Same final answer with and without RAG-3 (of 210) ===")
        for m in lm:
            fa = {(r["question_id"], r["condition"]): re.sub(r"\s+", " ", r["final_answer_extracted"].strip()).lower() for r in rows_by_model[m]}
            L.append(f"  {m:<18}{sum(fa[(q, 'rag_k3')] == fa[(q, 'closed_book')] for q in allq)}")
        rb = {(r["question_id"], r["condition"]): r for r in rows_by_model["Llama Base"]}
        L.append("\n=== Llama Base: accuracy when the gold chunk is / is not retrieved (closed-book on same questions) ===")
        for c in rag:
            hit = [q for q in allq if rb[(q, c)]["gold_in_top_k"] == "yes"]
            f = lambda qq, cc: 100 * sum(cor("Llama Base", q, cc) for q in qq) / max(1, len(qq))
            L.append(f"  {SH[c]:<6} gold retrieved (n={len(hit)}): {f(hit, c):5.1f}  vs closed {f(hit, 'closed_book'):5.1f}")
        open(os.path.join(args.out, "T12_llama.txt"), "w", encoding="utf-8").write("\n".join(L))

    # ---------- T13 step-matched control: Plain SFT trained 4 epochs (same updates as passage formats) ----------
    p4 = [n for n in ["Plain SFT 4ep", "Plain SFT 4ep (seed 7)", "Plain SFT 4ep (seed 13)"] if n in rows_by_model]
    if p4:
        nl4 = [n.replace("Plain SFT 4ep", "No-labels") for n in p4]
        L = ["Plain SFT trained for 4 epochs (about 124 optimizer steps, the same as the 980-example passage formats).",
             f"Runs: {', '.join(p4)}; paired with {', '.join(nl4)}.\n",
             f"{'Model':<26}" + "".join(f"{SH[c]:>9}" for c in CONDS)]
        for m in p4:
            L.append(f"{m:<26}" + "".join(f"{100 * sum(cor(m, q, c) for q in qs(c)) / len(qs(c)):9.1f}" for c in CONDS))
        L.append("\n=== Retrieval effect of 4-epoch Plain SFT (question-level) ===")
        for label, conds in [("RAG-1/3/5", rag), ("RAG-5", ["rag_k5"]), ("Distractor vs closed (84)", ["distractor"])]:
            qq = qs(conds[0])
            d = [sum(cor(m, q, c) - cor(m, q, "closed_book") for m in p4 for c in conds) for q in qq]
            e, lo, hi, p = qtest(d, len(qq) * len(p4) * len(conds))
            L.append(f"  {label:<28}{e:+6.1f}  [{lo:+5.1f}, {hi:+5.1f}]  p={p:.4f}")
        L.append("\n=== No-labels minus 4-epoch Plain SFT (same seeds) ===")
        for label, conds, qq in [("Closed book", ["closed_book"], allq), ("RAG-1/3/5", rag, allq), ("Distractor", ["distractor"], qs("distractor"))]:
            d = [sum(cor(a, q, c) - cor(b, q, c) for a, b in zip(nl4, p4) for c in conds) for q in qq]
            e, lo, hi, p = qtest(d, len(qq) * len(p4) * len(conds))
            L.append(f"  {label:<14}{e:+6.1f}  [{lo:+5.1f}, {hi:+5.1f}]  p={p:.4f}")
        d = [sum((sum(cor(a, q, c) for c in rag) / 3 - cor(a, q, "closed_book")) - (sum(cor(b, q, c) for c in rag) / 3 - cor(b, q, "closed_book")) for a, b in zip(nl4, p4)) for q in allq]
        e, lo, hi, p = qtest(d, len(allq) * len(p4))
        L.append(f"  Difference in retrieval effect  {e:+6.1f}  [{lo:+5.1f}, {hi:+5.1f}]  p={p:.4f}")
        open(os.path.join(args.out, "T13_step_matched_control.txt"), "w", encoding="utf-8").write("\n".join(L))

    # ---------- T4 significance with Holm ----------
    L = ["McNemar exact tests (two-sided). b/c = questions only the first / only the second model got right.",
         "Holm correction is applied within each family of comparisons.\n"]

    def pair(a, b, conds, sub=None):
        x = y = 0
        for c in conds:
            for q in qs(c, sub):
                x += cor(a, q, c) and not cor(b, q, c)
                y += cor(b, q, c) and not cor(a, q, c)
        return x, y

    others = [m for m in models if m not in ("Ours",) and not m.startswith("Llama") and "4ep" not in m]
    fams = {
        "F1: Ours vs every other model, pooled over all 7 conditions":
            [(f"Ours vs {m}", *pair("Ours", m, CONDS)) for m in others],
        "F2: Ours vs Base, per condition":
            [(f"{SH[c]}", *pair("Ours", "Base", [c])) for c in CONDS],
        "F3: retrieval effect within each model (RAG-3 vs own closed book)":
            [(m, *pair(m, m, [])) for m in []],  # filled below
        "F4: 41 wrong-method questions, Oracle+Distractor, Ours vs others":
            [(f"Ours vs {m}", *pair("Ours", m, ["oracle_plus_distractor"],
                                    lambda q: bench[q]["distractor_type"] == "related_but_wrong_method"))
             for m in others],
    }
    f3 = []
    for m in models:
        qq = qs("rag_k3")
        lost = sum(cor(m, q, "closed_book") and not cor(m, q, "rag_k3") for q in qq)
        gained = sum(cor(m, q, "rag_k3") and not cor(m, q, "closed_book") for q in qq)
        f3.append((f"{m}: closed->RAG-3 (lost/gained)", lost, gained))
    fams["F3: retrieval effect within each model (RAG-3 vs own closed book)"] = f3
    for fam, items in fams.items():
        L.append(f"=== {fam} ===")
        res = holm([(lab, mcnemar(b, c)) for lab, b, c in items])
        for (lab, b, c), (_, p, ph) in zip(items, res):
            star = " *" if ph < 0.05 else ""
            L.append(f"  {lab:<45} {b:>4}/{c:<4} p={p:.4f}  p_holm={ph:.4f}{star}")
        L.append("")
    L.append("* = significant at 0.05 after Holm correction")
    open(os.path.join(args.out, "T4_significance_holm.txt"), "w", encoding="utf-8").write("\n".join(L))

    # ---------- T3 method identification (Ours) ----------
    meth2ch = defaultdict(set)
    for ex, meth in EXERCISE_METHOD.items():
        ch = int(ex.split(".")[0])
        meth2ch[meth.lower()] |= {8, 9} if ch == 8 else {13, 14} if ch == 13 else {ch}
    tok = lambda s: set(re.findall(r"[a-z]+", s.lower()))

    def map_method(s):
        s = s.strip().lower()
        if s in meth2ch:
            return meth2ch[s], "exact"
        best, score = None, 0.0
        for k in meth2ch:
            j = len(tok(s) & tok(k)) / max(1, len(tok(s) | tok(k)))
            if j > score:
                best, score = k, j
        return (meth2ch[best], "fuzzy") if score >= 0.5 else (set(), "unmapped")

    out_rows, stats = [], defaultdict(Counter)
    for r in rows_by_model["Ours"]:
        resp, q, cond = r["model_response"], r["question_id"], r["condition"]
        qch = int(re.search(r"_CH(\d+)_", q).group(1))
        m = re.search(r"Method needed:\s*(.+)", resp)
        method = m.group(1).strip() if m else ""
        chs, how = map_method(method) if method else (set(), "missing")
        method_ok = qch in chs
        checks = {int(n): mark for n, mark in re.findall(r"\[Passage (\d+)\][^\n]*?([✓✗])", resp)}
        truth = {}
        if cond == "oracle":
            truth = {1: "✓"}
        elif cond == "distractor":
            truth = {1: "✗"}
        elif cond == "oracle_plus_distractor":
            truth = {1: "✓", 2: "✗"}
        elif cond.startswith("rag_k") and r.get("gold_rank"):
            truth = {int(r["gold_rank"]): "✓"}
        for n, t in truth.items():
            got = checks.get(n)
            kind = "accept relevant passage" if t == "✓" else "reject wrong-method passage"
            stats[f"{kind} ({SH[cond]})"]["correct" if got == t else "missing" if got is None else "wrong"] += 1
        stats["method line present"]["yes" if method else "no"] += 1
        if method:
            stats["method in correct chapter"]["yes" if method_ok else "no"] += 1
            stats["method mapping"][how] += 1
            stats[f"answer correct | method {'right' if method_ok else 'wrong'} chapter"][r["correctness_manual"]] += 1
        out_rows.append({"question_id": q, "condition": cond, "method_named": method, "mapping": how,
                         "method_in_correct_chapter": method_ok, "passage_checks": str(checks),
                         "expected_checks": str(truth), "correctness_manual": r["correctness_manual"]})
    write_csv(os.path.join(args.out, "T3_method_identification.csv"), out_rows, list(out_rows[0].keys()))
    L = ["Method identification by Ours (1 epoch), all 1218 answers.",
         "Chapter-level: the named method is counted correct if it is one of the training methods for the",
         "question's chapter. Passage checks are scored only where the truth is known (oracle = relevant,",
         "distractor = wrong method, RAG = the gold passage only).\n"]
    for k in sorted(stats):
        tot = sum(stats[k].values())
        L.append(f"{k:<55} " + ", ".join(f"{v}: {n} ({100 * n / tot:.1f}%)" for v, n in stats[k].most_common()))
    open(os.path.join(args.out, "T3_method_identification.txt"), "w", encoding="utf-8").write("\n".join(L))

    # ---------- T6 retrieval quality ----------
    L = ["Retrieval quality (identical for all models; taken from the Base runs).\n"]
    for c in ["rag_k1", "rag_k3", "rag_k5"]:
        rr = [idx[("Base", q, c)] for q in qs(c)]
        hit = sum(r["gold_in_top_k"] == "yes" for r in rr)
        L.append(f"Hit@{c[-1]}: {hit}/{len(rr)} = {100 * hit / len(rr):.1f}%")
    L.append("\nAccuracy split by whether the gold passage was retrieved (RAG-3):")
    for m in models:
        g = [cor(m, q, "rag_k3") for q in qs("rag_k3") if idx[("Base", q, "rag_k3")]["gold_in_top_k"] == "yes"]
        n = [cor(m, q, "rag_k3") for q in qs("rag_k3") if idx[("Base", q, "rag_k3")]["gold_in_top_k"] != "yes"]
        L.append(f"  {m:<20} gold retrieved: {100 * sum(g) / max(1, len(g)):5.1f}% (n={len(g)})   "
                 f"not retrieved: {100 * sum(n) / max(1, len(n)):5.1f}% (n={len(n)})")
    L.append("\nHit@3 by chapter:")
    for ch in range(1, 15):
        rr = [idx[("Base", q, "rag_k3")] for q in qs("rag_k3") if f"_CH{ch}_" in q]
        L.append(f"  Ch{ch:<3} {100 * sum(r['gold_in_top_k'] == 'yes' for r in rr) / len(rr):5.1f}%")
    open(os.path.join(args.out, "T6_retrieval_quality.txt"), "w", encoding="utf-8").write("\n".join(L))

    # ---------- T5 error analysis sheet ----------
    rnd = random.Random(42)
    wrong = [r for r in rows_by_model["Ours"] if r["correctness_manual"] == "incorrect"]
    sample = rnd.sample(wrong, min(50, len(wrong)))
    sheet = [{"id": i + 1, "question_id": r["question_id"], "condition": r["condition"],
              "question": bench[r["question_id"]]["question"],
              "reference_answer": bench[r["question_id"]]["reference_answer"],
              "model_final_answer": r["final_answer_extracted"],
              "model_response": r["model_response"][-1500:],
              "error_category": "", "notes": ""} for i, r in enumerate(sample)]
    write_csv(os.path.join(args.out, "T5_error_analysis_sheet.csv"), sheet, list(sheet[0].keys()))

    # ---------- T2 agreement sheets ----------
    # Built only from the original 8 models (never the seed-7 runs), so the sheets are always
    # identical to the first run, and never overwritten once they exist.
    if os.path.exists(os.path.join(args.out, "T2_grading_key.csv")):
        print("T2 sheets already exist - not overwritten.")
    else:
        pool = [r for m in models if "seed" not in m for r in rows_by_model[m]]
        by_label = defaultdict(list)
        for r in pool:
            by_label[r["correctness_manual"]].append(r)
        picks = rnd.sample(by_label["correct"], 50) + rnd.sample(by_label["incorrect"], 35) + \
            rnd.sample(by_label["partial"], 15)
        rnd.shuffle(picks)
        blind, key = [], []
        for i, r in enumerate(picks):
            b = bench[r["question_id"]]
            blind.append({"item": i + 1, "question": b["question"], "reference_answer": b["reference_answer"],
                          "model_response": r["model_response"][-2000:],
                          "your_label (correct/partial/incorrect)": ""})
            key.append({"item": i + 1, "run_id": r["run_id"], "label": r["correctness_manual"]})
        write_csv(os.path.join(args.out, "T2_grading_sheet_BLIND.csv"), blind, list(blind[0].keys()))
        write_csv(os.path.join(args.out, "T2_grading_key.csv"), key, list(key[0].keys()))

    if not os.path.exists(os.path.join(args.out, "T2_distractor_label_key.csv")):
        dl, dk = [], []
        for i, (q, b) in enumerate([(q, b) for q, b in bench.items() if b["distractor_eligible"] == "True"]):
            dl.append({"item": i + 1, "target_question": b["question"], "distractor_passage": b["distractor_context"],
                       "does_the_distractor_need_a_DIFFERENT_method (yes/no)": "",
                       "does_the_distractor_give_the_answer (yes/no)": ""})
            dk.append({"item": i + 1, "question_id": q, "distractor_type": b["distractor_type"]})
        write_csv(os.path.join(args.out, "T2_distractor_label_sheet.csv"), dl, list(dl[0].keys()))
        write_csv(os.path.join(args.out, "T2_distractor_label_key.csv"), dk, list(dk[0].keys()))

    print(f"Done. Files written to {args.out}/:")
    for f in sorted(os.listdir(args.out)):
        print("  ", f)


if __name__ == "__main__":
    main()
