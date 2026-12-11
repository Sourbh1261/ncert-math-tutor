"""Accuracy vs compute table and plot. CPU only; read-only on results and labels.   python accuracy_compute_frontier.py
Accuracy = strict ('correct' = 1) with final labels (known_all.json via (question_id, grade_new.key_of(row))), mean over seeds of per-seed accuracy;
CI = bootstrap over questions (5,000 resamples, random.Random(12345)), per-question score first averaged over seeds.
Tokens = mean of `output_tokens` over all rows of the configuration; latency = median of `latency_s` over all rows. Missing columns -> 'tokens NOT LOGGED' (never estimated).
Writes accuracy_compute_frontier.csv, .md, accuracy_compute_frontier.png, .pdf"""
import csv, json, random, statistics as st
from grade_new import key_of
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

K = {(q, a): l for q, a, l in json.load(open("known_all.json", encoding="utf-8"))}
R = "results_v2/"


def rd(f):
    return list(csv.DictReader(open(R + f, newline="", encoding="utf-8-sig")))


def sel(rows, **kw):
    return [r for r in rows if all(r.get(k) == v for k, v in kw.items())]


SCRIPT = "python accuracy_compute_frontier.py"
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
    lat = [float(r["latency_s"]) for r in allrows if r.get("latency_s")]
    tk = [float(r["output_tokens"]) for r in allrows if r.get("output_tokens") not in (None, "")]
    c.update(acc=100 * sum(sc) / 210, lo=bs[125], hi=bs[4874], tok=(st.mean(tk) if len(tk) == len(allrows) else None), lat=st.median(lat), nrows=len(allrows))
    rows.append({"configuration": c["name"], "condition": "closed book" if c["cond"] == "closed_book" else "RAG-3", "regime": c["regime"],
                 "strict_accuracy_pct": f"{c['acc']:.1f}", "bootstrap_95ci_low": f"{c['lo']:.1f}", "bootstrap_95ci_high": f"{c['hi']:.1f}",
                 "mean_output_tokens": f"{c['tok']:.0f}" if c["tok"] is not None else "tokens NOT LOGGED", "median_latency_s": f"{c['lat']:.1f}",
                 "n_seeds": c["seeds"], "rows_used": c["nrows"], "source_file": c["src"], "command": SCRIPT})
cols = list(rows[0].keys())
w = csv.DictWriter(open("accuracy_compute_frontier.csv", "w", newline="", encoding="utf-8-sig"), fieldnames=cols)
w.writeheader()
w.writerows(rows)
md = ["# Accuracy vs compute", "",
      "Strict accuracy on final labels (`known_all.json`), mean over seeds; bootstrap 95% CI over the 210 questions (5,000 resamples, `Random(12345)`, per-question score averaged over seeds first). "
      "Mean output tokens and median latency are over all rows of the configuration (latency = wall clock of the Ollama call(s); closed-book rows have no retrieval time; forced runs include both calls and used num_ctx 10,240). "
      "Where `output_tokens` is not stored the cell says **tokens NOT LOGGED** and the point is left off the plot. Forced-budget thinking was run closed book only (no RAG-3 row). Command for every row: `python accuracy_compute_frontier.py`.", "",
      "| Configuration | Condition | Accuracy (%) | 95% CI | Mean output tokens | Median latency (s) | Seeds | Rows | Source file |", "|---|---|---|---|---|---|---|---|---|"]
for r in rows:
    md.append(f"| {r['configuration']} | {r['condition']} | {r['strict_accuracy_pct']} | [{r['bootstrap_95ci_low']}, {r['bootstrap_95ci_high']}] | {r['mean_output_tokens']} | {r['median_latency_s']} | {r['n_seeds']} | {r['rows_used']} | `{r['source_file']}` |")
md += ["", "Plot: `accuracy_compute_frontier.png` / `.pdf` (accuracy against mean output tokens; filled markers = closed book, open markers = RAG-3; one marker shape per family; vertical bars = 95% CI). Plain SFT and No-labels have no logged token counts and are not plotted."]
open("accuracy_compute_frontier.md", "w", encoding="utf-8").write("\n".join(md))

M = {"greedy": ("o", "No thinking, greedy (A-prime)"), "sampled1024": ("s", "No thinking, sampled 1,024 (B)"), "sampled7168": ("^", "No thinking, sampled 7,168 (C)"),
     "forced": ("D", "Forced thinking (1,024 / 2,048 / 4,096)"), "thinking": ("*", "Thinking, unforced (D)")}
fig, ax = plt.subplots(figsize=(7.2, 4.6))
done = set()
for c in C:
    if c["tok"] is None or c["family"] not in M:
        continue
    mk, lab = M[c["family"]]
    filled = c["cond"] == "closed_book"
    ax.errorbar(c["tok"], c["acc"], yerr=[[c["acc"] - c["lo"]], [c["hi"] - c["acc"]]], fmt=mk, ms=11 if mk == "*" else 7, mfc="black" if filled else "white", mec="black",
                ecolor="0.45", elinewidth=1, capsize=2, color="black", label=lab if c["family"] not in done else None)
    done.add(c["family"])
    if c["family"] == "forced":
        ax.annotate(c["name"].split()[-1], (c["tok"], c["acc"]), textcoords="offset points", xytext=(6, -12), fontsize=7)
ax.plot([], [], "ko", mfc="black", ms=6, ls="", label="filled = closed book")
ax.plot([], [], "ko", mfc="white", ms=6, ls="", label="open = RAG-3")
ax.set_xlabel("Mean output tokens per answer")
ax.set_ylabel("Strict accuracy (%)")
ax.set_ylim(50, 100)
ax.grid(True, color="0.85", lw=0.6)
ax.legend(fontsize=7, loc="lower right", frameon=True)
fig.tight_layout()
fig.savefig("accuracy_compute_frontier.png", dpi=200)
fig.savefig("accuracy_compute_frontier.pdf")
print(open("accuracy_compute_frontier.md", encoding="utf-8").read())
