"""Relabel known_all.json entries of CH9_Q009 and CH8_Q013 after the key corrections confirmed by the user (2026-11-30).
CH9_Q009 new key 50/3 m: correct iff the answer's value is 50/3 (16.67). CH8_Q013 new key A = 45, B = 26.57 (arctan 1/2).
Writes known_all_keyfix.json (the original known_all.json is untouched here) and key_relabel_log.csv (old vs new, every entry)."""
import json, csv
k = json.load(open("known_all.json", encoding="utf-8"))
new_c = {  # entry index -> new label, decided by reading each answer text against the corrected key
 # CH9_Q009: 50/3 answers
 8228: "c", 8458: "c", 8556: "c", 9324: "c", 9823: "c",
 # CH8_Q013: B = 15 no longer correct
 4450: "i", 4452: "i", 1661: "i", 1662: "i",
 # CH8_Q013: A = 45, B = 26.56/26.57 now correct
 9433: "c", 9806: "c"}
log = []
for i, lab in new_c.items():
    q, a, old = k[i]; log.append((i, q, a[:100], old, lab, "key correction"))
    k[i][2] = lab
json.dump(k, open("known_all_keyfix.json", "w", encoding="utf-8"))
w = csv.writer(open("key_relabel_log.csv", "w", newline="", encoding="utf-8-sig")); w.writerow(["entry", "question", "answer", "old_label", "new_label", "reason"]); w.writerows(log)
print(len(log), "entries relabelled")
