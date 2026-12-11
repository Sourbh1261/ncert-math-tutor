"""Write grading_judgement_calls_<tag>.txt: every NEW unique answer with label, suggestion and (where I wrote one) the reason.
usage: python judgelog.py <tag> <to_label_csv> <notes_file>   notes_file lines: 'index|reason'. Read-only on labels."""
import csv, json, sys
tag, tl, nf = sys.argv[1:4]
lab = json.load(open(f"labels2_{tag}.json")); rows = list(csv.DictReader(open(tl, encoding="utf-8-sig")))
notes = {}
for l in open(nf, encoding="utf-8"):
    if "|" in l: i, t = l.rstrip("\n").split("|", 1); notes[int(i)] = t
M = {"c": "correct", "p": "partial", "i": "incorrect"}
out = [f"Grading judgement calls, {tl} (answer text only, grade_new.py rules, precedents in known_all.json). AI-assisted; overrule any line.",
       "Columns: index | question | reference | model final answer | LABEL | script suggestion | reason ('-' = direct comparison with the key, no judgement needed)", ""]
ov = 0
for i, r in enumerate(rows):
    l = lab[str(i)]
    if r["suggestion"] and r["suggestion"] != l: ov += 1
    out.append(f"#{i} | {r['question_id']} | REF: {r['reference_answer'][:80]} | ANS: {r['final_answer'][:200]} | {M[l].upper()} | sugg={r['suggestion'] or '-'} | {notes.get(i, '-')}")
out.insert(2, f"{len(rows)} answers labelled; {ov} differ from the script suggestion; {len(notes)} carry a written reason.")
open(f"grading_judgement_calls_{tag}.txt", "w", encoding="utf-8").write("\n".join(out))
print(len(rows), ov, len(notes))
