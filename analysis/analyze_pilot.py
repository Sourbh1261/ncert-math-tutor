"""Step 3: turn pilot_results.csv into the decomposition table.

Uses correctness_manual where you filled it, otherwise falls back to the automatic
pre-label. 'partial' counts as NOT correct (strict). Stdlib only.

  python analyze_pilot.py --results pilot_results.csv --k 3
"""
import argparse
import csv
from collections import defaultdict


def label(row):
    m = (row.get("correctness_manual") or "").strip().lower()
    if m in ("correct", "partial", "incorrect"):
        return m
    a = row.get("correctness_auto", "")
    return {"auto_correct": "correct", "auto_incorrect": "incorrect"}.get(a, "unlabeled")


def ok(x):
    return x == "correct"


def bad(x):
    return x in ("incorrect", "partial")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="pilot_results.csv")
    ap.add_argument("--k", type=int, default=3, help="which rag_k to use for harm/benefit")
    ap.add_argument("--summary-out", default="pilot_summary.csv")
    args = ap.parse_args()

    with open(args.results, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    data = defaultdict(dict)        # (model, qid) -> {condition: label}
    meta = {}                       # (model, qid) -> gold_in_top_k for the chosen k
    qtype = {}
    for r in rows:
        key = (r["model"], r["question_id"])
        data[key][r["condition"]] = label(r)
        qtype[key] = r.get("question_type", "")
        if r["condition"] == f"rag_k{args.k}":
            meta[key] = r.get("gold_in_top_k", "n/a")

    rk = f"rag_k{args.k}"
    out_rows = []
    for model in sorted({k[0] for k in data}):
        keys = [k for k in data if k[0] == model]
        print(f"\n=== {model}  ({len(keys)} questions) ===")

        # accuracy per condition
        conds = sorted({c for k in keys for c in data[k]})
        for c in conds:
            labs = [data[k][c] for k in keys if c in data[k]]
            n_ok = sum(ok(x) for x in labs)
            n_un = sum(x == "unlabeled" for x in labs)
            print(f"  {c:<24} {n_ok}/{len(labs)} correct" + (f"  ({n_un} unlabeled)" if n_un else ""))
            out_rows.append({"model": model, "metric": f"acc_{c}", "count": n_ok, "of": len(labs)})

        def count(pred):
            return sum(1 for k in keys if pred(data[k], meta.get(k)))

        m = {
            "retrieval_harm      (closed ok  -> RAG bad)":
                count(lambda d, g: ok(d.get("closed_book", "")) and bad(d.get(rk, ""))),
            "retrieval_benefit   (closed bad -> RAG ok)":
                count(lambda d, g: bad(d.get("closed_book", "")) and ok(d.get(rk, ""))),
            "retrieval_failure   (RAG bad, gold not in top-k, oracle ok)":
                count(lambda d, g: bad(d.get(rk, "")) and g == "no" and ok(d.get("oracle", ""))),
            "RAG bad although gold WAS retrieved":
                count(lambda d, g: bad(d.get(rk, "")) and g == "yes"),
            "utilization_failure (oracle bad)":
                count(lambda d, g: bad(d.get("oracle", ""))),
            "distractor_alone_harm (closed/oracle ok -> distractor bad)":
                count(lambda d, g: (ok(d.get("closed_book", "")) or ok(d.get("oracle", "")))
                      and bad(d.get("distractor", ""))),
            "gold+distractor_harm (oracle ok -> oracle+distractor bad)":
                count(lambda d, g: ok(d.get("oracle", "")) and bad(d.get("oracle_plus_distractor", ""))),
        }
        print(f"  --- decomposition using {rk} ---")
        for name, v in m.items():
            print(f"  {name:<62} {v}")
            out_rows.append({"model": model, "metric": name.split("(")[0].strip(), "count": v,
                             "of": len(keys)})

        # by question type
        types = sorted({qtype[k] for k in keys if qtype[k]})
        if types:
            print("  --- accuracy by question type (closed_book / rag / oracle) ---")
            for t in types:
                ks = [k for k in keys if qtype[k] == t]
                def acc(c):
                    return f"{sum(ok(data[k].get(c, '')) for k in ks)}/{len(ks)}"
                print(f"  {t:<14} {acc('closed_book'):>6} {acc(rk):>6} {acc('oracle'):>6}")

    with open(args.summary_out, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["model", "metric", "count", "of"])
        w.writeheader()
        w.writerows(out_rows)
    print(f"\nSaved {args.summary_out}")


if __name__ == "__main__":
    main()
