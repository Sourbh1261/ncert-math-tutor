"""Exploratory: H1-H4 on final labels with 4 questions excluded (damaged wording or corrected keys). Read-only; writes nothing.
Reuses the exact code of run_phase4_analysis.py up to the primary-family definitions (same data, tests, seeds, Holm), then restricts every
per-question difference to the remaining questions.   python h1_h4_exclusion.py"""
import sys
EXCL = {"C10_MATH_CH2_Q011", "C10_MATH_CH8_Q009", "C10_MATH_CH8_Q013", "C10_MATH_CH9_Q009"}
src = open("run_phase4_analysis.py", encoding="utf-8").read()
src = src[:src.index("res = [test(d) for _, d in prim]")]
sys.argv = ["run_phase4_analysis.py", "--labels", "known_all.json", "--out", "NUL_unused.md"]
g = {"__name__": "x"}; exec(compile(src, "run_phase4_analysis.py", "exec"), g)
test, holm, prim, H2b, H1b, H4_3 = g["test"], g["holm"], g["prim"], g["H2b"], g["H1b"], g["H4_3"]
keep = lambda d: {q: v for q, v in d.items() if q not in EXCL}
rows = []
for name, d in prim:
    full, ex = test(d), test(keep(d)); rows.append((name, full, ex))
adj_full = holm([r[1][3] for r in rows]); adj_ex = holm([r[2][3] for r in rows])
for (name, full, ex), af, ae in zip(rows, adj_full, adj_ex):
    print(f"{name.split()[0]} | all 210: {full[0]:+.1f} [{full[1]:+.1f}, {full[2]:+.1f}] p={full[3]:.4f} Holm={af:.4f} n={full[4]} | excl: {ex[0]:+.1f} [{ex[1]:+.1f}, {ex[2]:+.1f}] p={ex[3]:.4f} Holm={ae:.4f} n={ex[4]}")
t = test(keep(H2b)); print("H2 two-run baseline excl:", f"{t[0]:+.1f} [{t[1]:+.1f}, {t[2]:+.1f}] p={t[3]:.4f}", "| all:", f"{test(H2b)[0]:+.1f} p={test(H2b)[3]:.4f}")
