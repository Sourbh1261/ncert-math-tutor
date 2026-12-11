"""v3 (2026-11-30): rule restricted to keys whose numbers are all non-integer decimals. Apply the approved decimal-tolerance rule to the key-corrected labels.
Rule: a number a in an answer matches the key value k if |a - k| <= max(0.1% of |k|, half a unit in the last printed decimal of k).
An answer is numerically correct when every key number is matched by some answer number (key made of plain numbers, at most 3 numbers).
Applied exactly as scanned in tolerance_rule_proposal.md:
  A: label i or p, numerically correct under the rule but not under the exact (half-unit only) comparison  ->  c
  B: label c, key and answer each one plain number, answer outside the rule -> i
  C (listed, NOT changed): label c, several numbers, answer outside the rule -> reported for review
Input known_all_keyfix.json (benchmark already corrected). Output known_all_final_v3.json, tolerance_relabel_log_v3.csv."""
import csv, json, re
from fractions import Fraction
BENCH = "benchmark/benchmark_ch1_14_210q_experiment_FINAL_V5.csv"
key = {r["question_id"]: r["reference_answer"] for r in csv.DictReader(open(BENCH, encoding="utf-8-sig"))}
known = json.load(open("known_all_keyfix.json", encoding="utf-8"))
NUM = re.compile(r"(?<![\w.])-?\d+(?:\.\d+)?(?:\s*/\s*\d+(?:\.\d+)?)?")
ROMAN = re.compile(r"\((?:i{1,3}|iv|v|a|b|c|d)\)", re.I)
def nums(text):
    text = ROMAN.sub(" ", text.replace("−", "-").replace("–", "-")); out = []
    for m in NUM.finditer(text):
        tok = m.group().replace(" ", "")
        try: val = float(Fraction(tok)) if "/" in tok else float(tok)
        except Exception: continue
        out.append((val, len(tok.split(".")[1]) if "." in tok and "/" not in tok else 0))
    return out
bad = re.compile(r"sqrt|√|π|\bpi\b|\^|x\s*=|\bAB\b|[a-zA-Z]\s*\(")
def assessable(k, a): return not bad.search(k) and not bad.search(a) and 1 <= len(nums(k)) <= 3 and all(d > 0 for _, d in nums(k))  # v3: only keys whose numbers are all non-integer decimals; integers and fractions must match exactly
def match(kv, kd, av, rel): return abs(av - kv) <= max(rel * abs(kv), 0.5 * 10 ** (-kd) if kd > 0 else 0.0)
def rule(k, a): ans = [v for v, _ in nums(a)]; return all(any(match(kv, kd, av, 0.001) for av in ans) for kv, kd in nums(k))
def exact(k, a): ans = [v for v, _ in nums(a)]; return all(any(abs(av - kv) <= 0.5 * 10 ** (-kd) + 1e-9 for av in ans) for kv, kd in nums(k))
log, listC = [], []
for i, (q, a, lab) in enumerate(known):
    if q not in key or a.startswith("NOFINAL"): continue
    k = key[q]
    if not assessable(k, a): continue
    r, e = rule(k, a), exact(k, a)
    if lab in ("i", "p") and r and not e:
        log.append((i, q, k[:60], a[:100], lab, "c", "A: within the tolerance rule")); known[i][2] = "c"
    elif lab == "c" and not r and len(nums(k)) == 1 and len(nums(a)) == 1:
        log.append((i, q, k[:60], a[:100], lab, "i", "B: outside the tolerance rule")); known[i][2] = "i"
    elif lab == "c" and not r:
        listC.append((i, q, k[:60], a[:100]))
json.dump(known, open("known_all_final_v3.json", "w", encoding="utf-8"))
w = csv.writer(open("tolerance_relabel_log_v3.csv", "w", newline="", encoding="utf-8-sig")); w.writerow(["entry", "question", "key", "answer", "old_label", "new_label", "reason"]); w.writerows(log)
w = csv.writer(open("tolerance_listC_review_not_changed_v3.csv", "w", newline="", encoding="utf-8-sig")); w.writerow(["entry", "question", "key", "answer (label c, outside rule, several numbers)"]); w.writerows(listC)
print(len(log), "relabelled;", sum(r[5] == "c" for r in log), "to c,", sum(r[5] == "i" for r in log), "to i;", len(listC), "list C entries for review")
for r in log: print(r[1][9:], r[4], "->", r[5], "|", r[2], "|", r[3][:70])
