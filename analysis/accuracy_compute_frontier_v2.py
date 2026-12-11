"""Accuracy vs compute table v2 (adds mean latency, mean prompt tokens, forced-vs-unforced paired tests). CPU only; read-only on results and labels.   python accuracy_compute_frontier_v2.py
Accuracy = strict ('correct' = 1) with final labels (known_all.json via (question_id, grade_new.key_of(row))), mean over seeds of per-seed accuracy;
CI = bootstrap over questions (5,000 resamples, random.Random(12345)), per-question score first averaged over seeds.
Tokens = mean of `output_tokens` over all rows of the configuration; latency = median of `latency_s` over all rows. Missing columns -> 'tokens NOT LOGGED' (never estimated).
Writes accuracy_compute_frontier_v2.csv, .md"""
import csv, json, random, statistics as st
from grade_new import key_of

K = {(q, a): l for q, a, l in json.load(open("known_all.json", encoding="utf-8"))}
R = "results_v2/"


def rd(f):
    return list(csv.DictReader(open(R + f, newline="", encoding="utf-8-sig")))


def sel(rows, **kw):
    return [r for r in rows if all(r.get(k) == v for k, v in kw.items())]


SCRIPT = "python accuracy_compute_frontier_v2.py"
BASE, THK = "qwen3-ncert-base", "qwen3-ncert-base-think"
v2, bl = rd("eval_v2_annotated.csv"), rd("eval_v2_baselines_annotated.csv")
gr, samp = rd("eval_rev_greedy_repeat_annotated.csv"), rd("eval_nothink_temp06_seed42_annotated.csv")
b42, b713 = rd("eval_rev_budget_annotated.csv"), rd("eval_rev_budget_s7_13_annotated.csv")
frc = rd("eval_rev_forcing_annotated.csv")
t42 = rd("eval_think_recite_seed42_annotated.csv")
t7c, t13c = rd("eval_think_extra_seed7_annotated.csv"), rd("eval_think_extra_seed13_annotated.csv")
t7r, t13r = rd("eval_think_rag3_seed7_annotated.csv"), rd("eval_think_rag3_seed13_annotated.csv")


def cfg(name, family, cond, groups, src, seeds, regime):
    return dict(name=name, family=family, cond=cond, groups=groups, src=src, seeds=seeds, regime=regime)


C = []
for cond in ("closed_book", "rag_k3"):
    C += [cfg("No thinking, greedy repeat (A-prime)", "greedy", cond, [sel(gr, model=BASE, condition=cond)], "results_v2/eval_rev_greedy_repeat_annotated.csv", 1, "greedy, 1,024 cap"),
          cfg("No thinking, sampled 1,024 (B)", "sampled1024", cond, [sel(samp, model=BASE, condition=cond)], "results_v2/eval_nothink_temp06_seed42_annotated.csv", 1, "T=0.6, 1,024 cap, seed 42"),
          cfg("No thinking, sampled 7,168 (C)", "sampled7168", cond, [sel(b42, condition=cond, seed="42")] + [sel(b713, condition=cond, seed=s) for s in ("7", "13")],
              "results_v2/eval_rev_budget_annotated.csv + eval_rev_budget_s7_13_annotated.csv", 3, "T=0.6, 7,168 cap, seeds 42, 7, 13")]
    if cond == "closed_book":
        C += [cfg(f"Forced thinking {b}", "forced", cond, [sel(frc, condition=cond, budget=b)], "results_v2/eval_rev_forcing_annotated.csv", 1, f"thinking cap {b}, seed 42, num_ctx 10,240") for b in ("1024", "2048", "4096")]
    extra = [sel(t7c, condition=cond), sel(t13c, condition=cond)] if cond == "closed_book" else [sel(t7r, condition=cond), sel(t13r, condition=cond)]
    C += [cfg("Thinking, unforced 7,168 (D)", "thinking", cond, [sel(t42, model=THK, condition=cond, mode="think")] + extra,
              "results_v2/eval_think_recite_seed42_annotated.csv + eval_think_extra_seed7/13 (closed book) or eval_think_rag3_seed7/13 (RAG-3)", 3, "T=0.6, 7,168 cap, seeds 42, 7, 13")]
    C += [cfg("Plain SFT, greedy", "plain", cond, [sel(bl, model="qwen3-ncert-plain-sft", condition=cond)], "results_v2/eval_v2_baselines_annotated.csv", 1, "greedy, seed 42"),
          cfg("No-labels, greedy", "nolabels", cond, [sel(bl, model="qwen3-ncert-method-nolabels", condition=cond)], "results_v2/eval_v2_baselines_annotated.csv", 1, "greedy, seed 42")]


def col(allrows, name):
    v = [r.get(name) for r in allrows]
    if any(x in (None, "") for x in v):
        return None
    return [float(x) for x in v]


def fm(x, f):
    return "NOT LOGGED" if x is None else f % x


rows = []
for c in C:
    per_seed = []
    for g in c["groups"]:
        d = {r["question_id"]: int(K.get((r["question_id"], key_of(r))) == "c") for r in g}
        assert len(d) == 210 == len(g), (c["name"], len(g))
        per_seed.append(d)
    qs = sorted(per_seed[0])
    sc = [sum(d[q] for d in per_seed) / len(per_seed) for q in qs]
    rng = random.Random(12345)
    bs = sorted(100 * sum(sc[rng.randrange(210)] for _ in range(210)) / 210 for _ in range(5000))
    allrows = [r for g in c["groups"] for r in g]
    lat, tk, pt = col(allrows, "latency_s"), col(allrows, "output_tokens"), col(allrows, "prompt_tokens")
    note = ""
    if c["family"] == "forced":
        note = "prompt_tokens = first call only (thinking call); output_tokens = first + second call summed; latency_s = both calls"
    elif tk is None:
        note = "output_tokens column absent in source file"
    rows.append({"configuration": c["name"], "condition": "closed book" if c["cond"] == "closed_book" else "RAG-3", "regime": c["regime"],
                 "strict_accuracy_pct": f"{100 * sum(sc) / 210:.1f}", "bootstrap_95ci_low": f"{bs[125]:.1f}", "bootstrap_95ci_high": f"{bs[4874]:.1f}",
                 "mean_output_tokens": fm(tk and st.mean(tk), "%.0f"), "mean_prompt_tokens": fm(pt and st.mean(pt), "%.0f"),
                 "median_latency_s": fm(lat and st.median(lat), "%.1f"), "mean_latency_s": fm(lat and st.mean(lat), "%.1f"),
                 "n_seeds": c["seeds"], "rows_used": len(allrows), "note": note, "source_file": c["src"], "command": SCRIPT})
assert len(rows) == 15
cols = list(rows[0].keys())
w = csv.DictWriter(open("accuracy_compute_frontier_v2.csv", "w", newline="", encoding="utf-8-sig"), fieldnames=cols)
w.writeheader()
w.writerows(rows)


def test(d):
    rng = random.Random(12345)
    v = list(d.values()); n = len(v); obs = sum(v)
    hits = sum(abs(sum(x if rng.random() < .5 else -x for x in v)) >= abs(obs) - 1e-12 for _ in range(10000))
    bs = sorted(100 * sum(v[rng.randrange(n)] for _ in v) / n for _ in range(5000))
    return 100 * obs / n, bs[125], bs[4874], (hits + 1) / 10001


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i]); adj = [0] * len(ps); run = 0
    for rank, i in enumerate(order):
        run = max(run, min(1, (len(ps) - rank) * ps[i])); adj[i] = run
    return adj


def score(g):
    d = {r["question_id"]: int(K.get((r["question_id"], key_of(r))) == "c") for r in g}
    assert len(d) == 210 == len(g)
    return d


D = score(sel(t42, model=THK, condition="closed_book", mode="think"))
res = []
for b in ("1024", "2048", "4096"):
    F = score(sel(frc, condition="closed_book", budget=b))
    res.append((b, test({q: F[q] - D[q] for q in D}), sum(F[q] > D[q] for q in D), sum(F[q] < D[q] for q in D)))
adj = holm([r[1][3] for r in res])

md = ["# Accuracy vs compute, v2", "",
      "Same 15 configurations as `accuracy_compute_frontier.csv`, plus mean latency and mean prompt tokens. Strict accuracy on final labels (`known_all.json`), mean over seeds; bootstrap 95% CI over the 210 questions (5,000 resamples, `Random(12345)`). "
      "Tokens and latency are means/medians over all rows of the configuration; **NOT LOGGED** = the source file has no such column (nothing estimated). "
      "Forced thinking rows: `prompt_tokens` is the **first call** (thinking call) only; `output_tokens` is the **sum of both calls**; `latency_s` covers both calls. Command for every row: `python accuracy_compute_frontier_v2.py`.", "",
      "| Configuration | Condition | Accuracy (%) | 95% CI | Mean output tokens | Mean prompt tokens | Median latency (s) | Mean latency (s) | Seeds | Rows | Source file |", "|---|---|---|---|---|---|---|---|---|---|---|"]
for r in rows:
    md.append(f"| {r['configuration']} | {r['condition']} | {r['strict_accuracy_pct']} | [{r['bootstrap_95ci_low']}, {r['bootstrap_95ci_high']}] | {r['mean_output_tokens']} | {r['mean_prompt_tokens']} | {r['median_latency_s']} | {r['mean_latency_s']} | {r['n_seeds']} | {r['rows_used']} | `{r['source_file']}` |")
md += ["", "## Forced vs unforced thinking, paired (EXPLORATORY)", "",
       "Closed book, seed 42 only, n = 210, final labels. Difference = forced budget minus unforced thinking D (`results_v2/eval_think_recite_seed42_annotated.csv`, model `qwen3-ncert-base-think`, mode `think`; forced rows from `results_v2/eval_rev_forcing_annotated.csv`), paired by question. "
       "Bootstrap 95% CI over questions (5,000), two-sided sign-flip permutation p (10,000, `Random(12345)`, same routine as `run_phase4_analysis.py`), Holm over these three comparisons. Not part of the pre-specified H1-H4 / S2-S5 families.", "",
       "| Forced budget minus D | Diff (pp) | 95% CI | Forced better / worse (questions) | p (perm.) | Holm-adj. p |", "|---|---|---|---|---|---|"]
for (b, t, up, dn), a in zip(res, adj):
    md.append(f"| {b} - D | {t[0]:+.1f} | [{t[1]:+.1f}, {t[2]:+.1f}] | {up} / {dn} | {t[3]:.4f} | {a:.4f} |")
md += ["", "Command: `python accuracy_compute_frontier_v2.py`."]
open("accuracy_compute_frontier_v2.md", "w", encoding="utf-8").write("\n".join(md))
print("\n".join(md))
