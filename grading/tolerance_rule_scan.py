"""Scan known_all.json (READ ONLY) for labels that a written decimal-tolerance rule would change.
Writes tolerance_rule_proposal.md. Changes no label and no file other than that report.
Run from ncert_pilot/:  python tolerance_rule_scan.py

Proposed rule (see the report): a numeric value in an answer matches the key value k if
    |a - k| <= max(0.001 * |k|, half a unit in the last printed decimal place of k)
An answer is 'numerically correct' when every number of the key is matched by some number of the answer.
Only keys made of plain numbers (integers, decimals, simple fractions) are assessed; answers or keys with pi, sqrt,
degrees-as-symbols or algebra are listed as 'not assessable' and are never touched by this scan."""
import csv
import json
import re
from fractions import Fraction

BENCH = "benchmark/benchmark_ch1_14_210q_experiment_FINAL_V5.csv"
key = {r["question_id"]: r["reference_answer"] for r in csv.DictReader(open(BENCH, encoding="utf-8-sig"))}
known = json.load(open("known_all.json", encoding="utf-8"))          # list of [question_id, answer, label]

NUM = re.compile(r"(?<![\w.])-?\d+(?:\.\d+)?(?:\s*/\s*\d+(?:\.\d+)?)?")
ROMAN = re.compile(r"\((?:i{1,3}|iv|v|a|b|c|d)\)", re.I)


def nums(text):
    text = ROMAN.sub(" ", text.replace("−", "-").replace("–", "-"))
    out = []
    for m in NUM.finditer(text):
        tok = m.group().replace(" ", "")
        try:
            val = float(Fraction(tok)) if "/" in tok else float(tok)
        except Exception:
            continue
        dec = len(tok.split(".")[1]) if "." in tok and "/" not in tok else 0
        out.append((val, dec))
    return out


def assessable(k, a):
    bad = re.compile(r"sqrt|√|π|\bpi\b|\^|x\s*=|\bAB\b|[a-zA-Z]\s*\(")
    return not bad.search(k) and not bad.search(a) and 1 <= len(nums(k)) <= 3


def match(kv, kdec, av, tol_rel):
    half_unit = 0.5 * 10 ** (-kdec)
    return abs(av - kv) <= max(tol_rel * abs(kv), half_unit if kdec > 0 else 0.0)


def numerically_correct(k, a, tol_rel):
    ans = [v for v, _ in nums(a)]
    return all(any(match(kv, kd, av, tol_rel) for av in ans) for kv, kd in nums(k))


def exact(k, a):
    """strict: every key number appears in the answer to within half a unit of the key's last decimal"""
    ans = [v for v, _ in nums(a)]
    return all(any(abs(av - kv) <= 0.5 * 10 ** (-kd) + 1e-9 for av in ans) for kv, kd in nums(k))


rows_up, rows_down, n_assess, n_not = [], [], 0, 0
for qid, ans, lab in known:
    if qid not in key or ans.startswith("NOFINAL"):
        continue
    k = key[qid]
    if not assessable(k, ans):
        n_not += 1
        continue
    n_assess += 1
    strict, rule = exact(k, ans), numerically_correct(k, ans, 0.001)
    if lab in ("i", "p") and rule and not strict:
        rows_up.append((qid[9:], lab, k[:60], ans[:70]))
    if lab == "c" and not rule and len(nums(k)) == 1 and len(nums(ans)) == 1:
        rows_down.append((qid[9:], lab, k[:60], ans[:70]))

L = ["# Decimal-tolerance rule: proposal (nothing has been changed)", "",
     "## Proposed rule (one rule for every numeric key)", "",
     "A number in an answer **matches** the key value `k` if `|a - k| <= max(0.1% of |k|, half a unit in the last printed decimal place of k)`.",
     "An answer is numerically correct when every number in the key is matched by some number in the final answer. This covers:",
     "* rounding differences (1847.85 vs 1847.83 is 0.001 %: matches);",
     "* the value of pi used (22/7 vs 3.14 is 0.05 %: matches; 3.1416 vs 3.14 is 0.05 %);",
     "* rounding to the key's own precision (a key of 75.9 accepts 75.9 +- 0.05, or +- 0.1 % if larger).",
     "It does not cover: 161.90 vs 162.68 (0.48 %: the question fixes sqrt(3) = 1.7, so the answer used another value: **no match**),",
     "21980 vs 22000 (0.09 %: matches, but the answer shows an arithmetic slip rather than a different pi: the rule would accept it, you may prefer a",
     "stricter 0.05 %), 57.0875 vs 57.19 (0.18 %: no match), 189.37 vs 189.97 (0.32 %: no match).",
     "Partial credit (p) is unchanged: the rule only decides whether a given number counts as equal to the key's number.", "",
     "Scope of this scan: `known_all.json` entries whose key and answer contain only plain numbers (integers, decimals, simple fractions), at most 3 numbers in the key.",
     f"Assessable entries: {n_assess}. Not assessable (pi, square roots, algebra, words, 4 or more numbers): {n_not} (not touched by any numeric rule).", "",
     f"## A. Currently incorrect or partial, would become numerically matching under the rule ({len(rows_up)} entries)", "",
     "| question | current | key | answer |", "|---|---|---|---|"]
L += [f"| {q} | {l} | {k} | {a} |" for q, l, k, a in rows_up] or ["| none | | | |"]
L += ["", f"## B. Currently correct, key and answer each contain exactly one number, and the answer would NOT match ({len(rows_down)} entries)", "",
      "A hit here means the current label is more generous than the rule. These need a decision; none is changed.", "",
      "| question | current | key | answer |", "|---|---|---|---|"]
L += [f"| {q} | {l} | {k} | {a} |" for q, l, k, a in rows_down] or ["| none | | | |"]
L += ["", "## Notes", "",
      "* CH3_Q009 'consistent and coincident' stays **incorrect** (no change proposed): the lines 4/3 x + 2/3 y = 8 (that is 2x + y = 12) and 2x + 3y = 12 intersect at (6, 0).",
      "  The question as stored is (4/3)x + (2/3)y = 8, which multiplies to 2x + y = 12.",
      "* The new-run answers labelled by hand in the context phase that the rule would touch: CH13_Q012 '1847.85' (already labelled c, consistent with the rule) and CH12_Q007 '21980' (labelled p; the rule at 0.1 % would make that number match).",
      "* No label was changed by this scan."]
open("tolerance_rule_proposal.md", "w", encoding="utf-8").write("\n".join(L))
print(f"assessable {n_assess}, not assessable {n_not}; A (would rise) {len(rows_up)}; B (would fall, to review) {len(rows_down)}")
