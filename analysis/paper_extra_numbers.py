import csv, random, statistics as st, sys, os
ORIG = r"c:/Users/Sourbh/OneDrive/Desktop/M.tech/Semester 3/Projects/rag/ncert_pilot/results_v2"
def rd(base, f):
    return list(csv.DictReader(open(os.path.join(base, f), newline="", encoding="utf-8-sig")))
def sc(rows, model, cond, mode=None):
    d = {r["question_id"]: int(r["correctness_manual"] == "correct") for r in rows if r["model"] == model and r["condition"] == cond and (mode is None or r.get("mode") == mode)}
    return d
def qtest(d):
    rng = random.Random(12345); v = list(d.values()); n = len(v); obs = sum(v)
    hits = sum(abs(sum(x if rng.random() < .5 else -x for x in v)) >= abs(obs) - 1e-12 for _ in range(10000))
    b = sorted(100 * sum(v[rng.randrange(n)] for _ in v) / n for _ in range(5000))
    return 100 * obs / n, b[125], b[4875], (hits + 1) / 10001
def diff(a, b): return {q: a[q] - b[q] for q in a if q in b}
def acc(d): return 100 * sum(d.values()) / len(d)
def fmt(t): return f"{t[0]:+.1f} [{t[1]:+.1f}, {t[2]:+.1f}] p={t[3]:.4f}"
for tag, base in (("STORED", ORIG), ("FINAL", ".")):
    R = lambda f: rd(os.path.join(base, "results_v2") if base == "." else base, f)
    print("=======", tag)
    v2 = R("eval_v2_annotated.csv"); bl = R("eval_v2_baselines_annotated.csv"); s7 = R("eval_v2_seed7_annotated.csv"); s13 = R("eval_v2_seed13_annotated.csv")
    ps7 = R("eval_v2_seed7_plainsft_annotated.csv"); ps13 = R("eval_v2_seed13_plainsft_annotated.csv"); p4 = R("eval_v2_seed42_plainsft_4ep_annotated.csv")
    B = "qwen3-ncert-base"
    cb = sc(v2, B, "closed_book"); orc = sc(v2, B, "oracle"); dis = sc(v2, B, "distractor"); od = sc(v2, B, "oracle_plus_distractor")
    print("greedy oracle - closed:", fmt(qtest(diff(orc, cb))), "| acc oracle", round(acc(orc),1), "closed", round(acc(cb),1))
    q84 = list(dis); sub = lambda d: {q: d[q] for q in q84}
    print("n84 closed", round(acc(sub(cb)),1), "dist", round(acc(dis),1), "orc+dis", round(acc(od),1), "| dist-closed", fmt(qtest(diff(dis, sub(cb)))), "| od-closed", fmt(qtest(diff(od, sub(cb)))))
    # method-passage 54 subset greedy oracle
    V7 = {r["question_id"]: r for r in csv.DictReader(open("benchmark/benchmark_ch1_14_210q_experiment_FINAL_V7.csv", encoding="utf-8-sig"))}
    m54 = [q for q in cb if V7[q]["gold_evidence_kind"] == "method_passage"]
    print("greedy oracle - closed on 54 method-passage:", len(m54), fmt(qtest({q: orc[q]-cb[q] for q in m54})))
    # gold retrieved split
    r3 = [r for r in v2 if r["model"] == B and r["condition"] == "rag_k3"]
    hit = {r["question_id"] for r in r3 if r["gold_in_top_k"] == "yes"}
    c3 = sc(v2, B, "rag_k3")
    print("RAG-3 gold hit n", len(hit), "acc", round(100*sum(c3[q] for q in hit)/len(hit),1), "closed same", round(100*sum(cb[q] for q in hit)/len(hit),1))
    miss = [q for q in c3 if q not in hit and any(r["question_id"]==q and r["gold_in_top_k"]=="no" for r in r3)]
    print("   miss n", len(miss), "acc", round(100*sum(c3[q] for q in miss)/len(miss),1), "closed", round(100*sum(cb[q] for q in miss)/len(miss),1))
    # FT table
    def ms(runs):
        return f"{st.mean(runs):.1f} ± {st.stdev(runs):.1f}"
    for name, specs in (("Plain SFT", [(v2 if False else bl, "qwen3-ncert-plain-sft"), (ps7, "qwen3-ncert-plain-sft-s7"), (ps13, "qwen3-ncert-plain-sft-s13")]),
                        ("No-labels(Passage)", [(bl, "qwen3-ncert-method-nolabels"), (s7, "qwen3-ncert-method-nolabels-s7"), (s13, "qwen3-ncert-method-nolabels-s13")])):
        out = []
        for cond in ("closed_book", "rag_k1", "rag_k3", "rag_k5"):
            out.append(ms([acc(sc(rows, m, cond)) for rows, m in specs]))
        print(name, "closed/RAG1/3/5:", out)
    print("Base closed/1/3/5:", [round(acc(sc(v2, B, c)),1) for c in ("closed_book","rag_k1","rag_k3","rag_k5")])
    print("Plain 4ep:", [round(acc(sc(p4, "qwen3-ncert-plain-sft-4ep-s42", c)),1) for c in ("closed_book","rag_k1","rag_k3","rag_k5")])
    # fine-tuning closed-book cost: Plain SFT 3-seed avg closed minus base closed
    pl = [sc(rows, m, "closed_book") for rows, m in ((bl,"qwen3-ncert-plain-sft"),(ps7,"qwen3-ncert-plain-sft-s7"),(ps13,"qwen3-ncert-plain-sft-s13"))]
    pavg = {q: sum(x[q] for x in pl)/3 for q in cb}
    print("Plain SFT closed (3-seed avg) minus Base closed:", fmt(qtest(diff(pavg, cb))))
    nl = [sc(rows, m, "closed_book") for rows, m in ((bl,"qwen3-ncert-method-nolabels"),(s7,"qwen3-ncert-method-nolabels-s7"),(s13,"qwen3-ncert-method-nolabels-s13"))]
    navg = {q: sum(x[q] for x in nl)/3 for q in cb}
    print("No-labels closed (3-seed avg) minus Base closed:", fmt(qtest(diff(navg, cb))))
    allft = {q: (sum(x[q] for x in pl)+sum(x[q] for x in nl))/6 for q in cb}
    print("Plain+No-labels closed pooled minus Base closed:", fmt(qtest(diff(allft, cb))))
    # thinking RAG-1 / RAG-5 vs closed seed 42
    te = R("eval_think_extra_seed42_annotated.csv"); tr = R("eval_think_recite_seed42_annotated.csv")
    T = "qwen3-ncert-base-think"
    tcb = sc(tr, T, "closed_book", "think")
    for c in ("rag_k1", "rag_k5"):
        print(f"think {c} - think closed (s42):", fmt(qtest(diff(sc(te, T, c, "think"), tcb))), round(acc(sc(te, T, c, "think")),1))
    # budget truncation curve (seed 42 thinking closed)
    rows = [r for r in tr if r["model"] == T and r["condition"] == "closed_book" and r["mode"] == "think"]
    for bud in (256, 512, 768, 1024, 1536, 2048, 3072, 4096, 7168):
        ok = 0
        for r in rows:
            toks = int(float(r.get("output_tokens") or 0))
            ok += (r["correctness_manual"] == "correct") and toks <= bud
        print("trunc", bud, round(100*ok/210,1), end=" | ")
    print()
    # Plain SFT per-seed RAG-1/3/5 mean effect
