"""Blank the textbook-passage column in the repo copies, and list other columns to review.
Run from inside the ncert-math-tutor folder:  python clean_repo.py
Only files inside this folder are touched. Your originals in ncert_pilot_organised are not."""
import csv, sys, pathlib, collections

csv.field_size_limit(min(sys.maxsize, 2**31 - 1))
ROOT = pathlib.Path(".").resolve()
BLANK = {                                     # columns that hold NCERT textbook passages
    "context_text", "oracle_context", "distractor_context", "gold_evidence_text",
    "oracle_context_original", "oracle_context_repaired",
    "retrieved_passages_shown_to_model",
}
WATCH = ("passage", "chunk", "context", "source_text", "textbook")  # names to flag for review
SKIP_DIRS = {".git"}

blanked, flagged = [], collections.defaultdict(list)
for p in sorted(ROOT.rglob("*.csv")):
    if SKIP_DIRS & set(p.parts):
        continue
    with open(p, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    if not rows:
        continue
    head = rows[0]
    hit = [i for i, c in enumerate(head) if c in BLANK]
    if hit:
        for r in rows[1:]:
            for i in hit:
                if i < len(r):
                    r[i] = ""
        with open(p, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows(rows)
        blanked.append(str(p.relative_to(ROOT)))
    for c in head:
        if c not in BLANK and any(w in c.lower() for w in WATCH):
            flagged[c].append(str(p.relative_to(ROOT)))

old = ROOT / "experiments/E01_phase1_diagnostic/raw/old_results/chunks_old.jsonl"
if old.exists():
    old.unlink()
    print("deleted", old.relative_to(ROOT))

print(f"\nBlanked textbook-passage columns in {len(blanked)} files.")
print("\nOther columns whose names suggest textbook text (review these):")
for c, fs in flagged.items():
    print(f"  {c}: {len(fs)} files, e.g. {fs[0]}")
print("\nJSON/JSONL files over 100 KB (may hold chunks):")
for p in sorted(ROOT.rglob("*.json*")):
    if SKIP_DIRS & set(p.parts):
        continue
    if p.stat().st_size > 100_000:
        print("  ", p.relative_to(ROOT), p.stat().st_size // 1000, "KB")
