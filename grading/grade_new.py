"""
Grade a new evaluation CSV consistently with all earlier grading.

Labels are stored per (question_id, normalised final answer) in known_all.json, so an answer
that was graded before gets the same label automatically. Only NEW answers need a decision.

  python grade_new.py list  results_v2\\eval_X.csv
      -> to_label_eval_X.csv : one row per NEW unique answer, with question, reference answer,
         the model's final answer, a suggestion, and an empty 'label' column.
         Fill 'label' with c (correct), p (partial) or i (incorrect).
  python grade_new.py apply results_v2\\eval_X.csv
      -> backs up known_all.json, adds the new labels, writes results_v2\\eval_X_annotated.csv

GRADING RULE (used for every earlier label - keep it identical):
  * Judge ONLY the "Final answer:" line against the reference answer.
  * No "Final answer:" line -> incorrect.
  * All parts right -> c. Some parts right / one part missing -> p. Otherwise i.
  * Proofs/"show that": graded on the stated conclusion.
  * Rounding to the reference's precision is fine; values computed with pi = 3.14 or 22/7 are both fine
    when the method is right (e.g. 14*3.14 = 43.96 accepted for 44).
  * A range or class interval where a single value is asked (e.g. mode = "30-35") -> wrong for that part.
  * The 'suggestion' column comes from matching number sets with earlier labels. It has been WRONG
    before (e.g. 50*sqrt(3)/3 vs 50*sqrt(3)). Always check it.
"""
import csv
import collections
import json
import os
import re
import shutil
import sys

BENCH = os.path.join("benchmark", "benchmark_ch1_14_210q_experiment_FINAL_V5.csv")
KNOWN = "known_all.json"


def norm(s):
    return re.sub(r"\s+", " ", (s or "").strip()).lower()


def key_of(r):
    has = bool(re.search(r"final answer\s*[:\-]", r["model_response"] or "", re.I))
    return norm(r["final_answer_extracted"]) if has else "NOFINAL::" + norm((r["model_response"] or "")[-300:])


def nums(s):
    s = s.replace("\\frac", "").replace("\\sqrt", "sqrt").replace("$", "").replace("\\", "")
    s = s.replace("−", "-").replace(",", " ")
    return tuple(sorted(set(re.findall(r"-?\d+(?:\.\d+)?", s))))


def main():
    mode, src = sys.argv[1], sys.argv[2]
    stem = os.path.splitext(os.path.basename(src))[0]
    tl = f"to_label_{stem}.csv"
    known = {(q, a): l for q, a, l in json.load(open(KNOWN, encoding="utf-8"))}
    rows = list(csv.DictReader(open(src, encoding="utf-8-sig")))
    bench = {r["question_id"]: r for r in csv.DictReader(open(BENCH, encoding="utf-8-sig"))}

    if mode == "list":
        bynum = collections.defaultdict(collections.Counter)
        for (q, a), l in known.items():
            if not a.startswith("NOFINAL"):
                bynum[(q, nums(a))][l] += 1
        new = {}
        for r in rows:
            k = (r["question_id"], key_of(r))
            if k not in known and k not in new:
                if k[1].startswith("NOFINAL"):
                    sug = "i"
                else:
                    c = bynum.get((k[0], nums(k[1])))
                    sug = c.most_common(1)[0][0] if c and nums(k[1]) else ""
                new[k] = sug
        with open(tl, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["question_id", "question", "reference_answer", "final_answer", "suggestion", "label"])
            for (q, a), sug in sorted(new.items()):
                b = bench.get(q, {})
                w.writerow([q, b.get("question", "")[:300], b.get("reference_answer", ""), a, sug, ""])
        print(f"{len(rows)} rows, {len(new)} new unique answers -> {tl}")

    elif mode == "apply":
        lab = list(csv.DictReader(open(tl, encoding="utf-8-sig")))
        missing = [r for r in lab if r["label"].strip().lower() not in ("c", "p", "i")]
        if missing:
            sys.exit(f"{len(missing)} rows in {tl} have no valid label (c/p/i). First: {missing[0]['question_id']}")
        shutil.copy(KNOWN, KNOWN.replace(".json", f"_backup_before_{stem}.json"))
        for r in lab:
            known[(r["question_id"], r["final_answer"])] = r["label"].strip().lower()
        json.dump([[q, a, l] for (q, a), l in known.items()], open(KNOWN, "w", encoding="utf-8"))
        M = {"c": "correct", "p": "partial", "i": "incorrect"}
        for r in rows:
            r["correctness_manual"] = M[known[(r["question_id"], key_of(r))]]
        out = os.path.join(os.path.dirname(src), f"{stem}_annotated.csv")
        with open(out, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader(); w.writerows(rows)
        acc = collections.defaultdict(list)
        for r in rows:
            acc[(r["model"], r["condition"])].append(r["correctness_manual"] == "correct")
        for (m, c), v in sorted(acc.items()):
            print(f"{m:32s} {c:24s} n={len(v):3d}  strict accuracy {100 * sum(v) / len(v):5.1f}%")
        print("written", out)


if __name__ == "__main__":
    main()
