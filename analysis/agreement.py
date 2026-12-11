"""
Test 2 (second half): agreement between the second person and the original labels.

Run after the second person has filled in:
  paper_tests/T2_grading_sheet_BLIND.csv      column "your_label (correct/partial/incorrect)"
  paper_tests/T2_distractor_label_sheet.csv   column "does_the_distractor_need_a_DIFFERENT_method (yes/no)"

Usage (from ncert_pilot/):
    python agreement.py
Output: paper_tests/T2_agreement.txt
"""
import csv
import glob
import os
from collections import Counter

D = "paper_tests"


def read(p):
    with open(os.path.join(D, p), newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(a) | set(b)) / (n * n)
    return po, (po - pe) / (1 - pe) if pe < 1 else 1.0


def norm(s):
    s = (s or "").strip().lower()
    return {"c": "correct", "p": "partial", "i": "incorrect", "y": "yes", "n": "no"}.get(s, s)


L = []
keyrows = read("T2_grading_key.csv")
key = {r["item"]: r["label"] for r in keyrows}
# Compare with the CURRENT labels (after any grading corrections), looked up by run_id in the
# annotated result files; fall back to the label saved in the key when a file is missing.
# The 1-epoch and 3-epoch runs of our model share one model name, so a run_id can occur twice;
# the answer text shown on the blind sheet tells them apart.
current = {}
for f in glob.glob(os.path.join("results_v2", "eval_v2*_annotated.csv")):
    with open(f, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            current.setdefault(r["run_id"], []).append((r["model_response"].strip(), r["correctness_manual"]))
shown = {r["item"]: r.get("model_response", "").strip() for r in read("T2_grading_sheet_BLIND.csv")}
updated = 0
for r in keyrows:
    cands = current.get(r["run_id"], [])
    match = [lab for resp, lab in cands if resp == shown.get(r["item"])] or ([cands[0][1]] if len(cands) == 1 else [])
    if match and match[0] != r["label"]:
        key[r["item"]] = match[0]
        updated += 1
if current:
    L.append(f"(compared with the current labels; {updated} of {len(keyrows)} key labels were corrected since the sheet was made)")
sheet = read("T2_grading_sheet_BLIND.csv")
col = [k for k in sheet[0] if k.startswith("your_label")][0]
pairs = [(key[r["item"]], norm(r[col])) for r in sheet if norm(r[col])]
if pairs:
    a, b = zip(*pairs)
    po, k = kappa(a, b)
    L.append(f"Answer grading: {len(pairs)} items, agreement {100 * po:.1f}%, Cohen's kappa {k:.3f}")
    a2 = ["correct" if x == "correct" else "not" for x in a]
    b2 = ["correct" if x == "correct" else "not" for x in b]
    po2, k2 = kappa(a2, b2)
    L.append(f"  correct vs not-correct: agreement {100 * po2:.1f}%, kappa {k2:.3f}")
    L.append("  confusion (original -> second grader): " + ", ".join(
        f"{x}->{y}: {n}" for (x, y), n in Counter(pairs).most_common()))
else:
    L.append("Answer grading sheet is not filled in yet.")

sheet, key = read("T2_distractor_label_sheet.csv"), {r["item"]: r["distractor_type"] for r in read("T2_distractor_label_key.csv")}
col = [k for k in sheet[0] if k.startswith("does_the_distractor_need")][0]
pairs = [("yes" if key[r["item"]] == "related_but_wrong_method" else "no", norm(r[col]))
         for r in sheet if norm(r[col]) in ("yes", "no")]
if pairs:
    a, b = zip(*pairs)
    po, k = kappa(a, b)
    L.append(f"\nWrong-method distractor label: {len(pairs)} items, agreement {100 * po:.1f}%, Cohen's kappa {k:.3f}")
    conf = [r["item"] for r in sheet if norm(r[col]) == "yes" and key[r["item"]] == "related_but_wrong_method"]
    L.append(f"  second person confirms 'different method' for {len(conf)} of the 41 wrong-method items")
else:
    L.append("\nDistractor label sheet is not filled in yet.")

open(os.path.join(D, "T2_agreement.txt"), "w", encoding="utf-8").write("\n".join(L))
print("\n".join(L))
