"""Writes error_analysis.csv from error_analysis_raw.json (built by error_analysis_build.py) + hand codes made by the agent."""
import csv, json
o = json.load(open("error_analysis_raw.json", encoding="utf-8"))
CAT = {"E1": "wrong value: arithmetic or reasoning slip in a worked solution", "E2": "wrong value with no working shown", "E3": "final line gives only part of a multi-part answer (body may be right)",
       "E4": "verdict reversed (yes/no, true/false, classification, MCQ letter)", "E5": "wrong formula or method", "E7": "gives up / cannot be determined / unfinished",
       "E8": "grading fragile (key or question text problem)", "E9": "unknown / baseline instability", "E10": "expression or formula only, no value", "E11": "content taken from the retrieved passage (copied number or theorem)"}
codes = {0: ("E3", "Body answers all four blanks correctly; final line states only (iv). Uses the 'Final answer' line rule."), 1: ("E4", "Bare MCQ letter 'C' (key A), no working. Cause not visible."),
 2: ("E2", "Bare '11 cm2' (key 77/8). 22 appears in the passages and in the question; link not visible."), 3: ("E1", "Uses (1/2) r^2 theta with a wrong angle conversion: 53.33 / 51.04 instead of 154/3."),
 4: ("E1", "Gives 154 for both parts (key 28.5, 235.5). Cause not visible."), 5: ("E3", "Solves only part (i), 7 pi cm, and stops."), 6: ("E1", "Sector 150.72 right; triangle part wrong, 98.76 instead of 88.44."),
 7: ("E1", "Starts with (115/360) pi 25^2 then drops the second-wiper and region factors; final 625.000."), 8: ("E1", "Right setup (80/360 x 3.14 x 16.5^2) but 852.15 x 2/9 slips to 189.36 (key 189.97)."),
 9: ("E5", "Writes 2 pi r theta / 360 (arc-length formula) for sector area."), 10: ("E5", "Hemisphere curved area taken as 2 pi r, not 2 pi r^2; 308 instead of 572."),
 11: ("E5", "Final answer is an unevaluated expression using h = 15.5 for the cone with a wrong decomposition."), 12: ("E10", "Gives 2 pi r(h+r) with values or the general expression, no number (key 220)."),
 13: ("E1", "Cone volume slips to 1.283 each (key 1.4667); gives 519.868. In the repeat run the same task gave a correct expression: unstable."), 14: ("E1", "Gives 160 (volume ratio slip); the repeat run gave 100."),
 15: ("E1", "Mean-based method stated, solves to f = 14 or 72 (key 20). 14 is also a frequency in a retrieved table; link not established."), 16: ("E1", "Mean of grouped data 12.075 vs 12.475 (arithmetic). Gold chunk not in the top 3."),
 17: ("E11", "Answers 39.71, the mean printed in a worked example for another table in retrieved passage 1 (Sigma f_i x_i = 1390, mean 39.71). Gold chunk not in top 3 (retrieval miss)."),
 18: ("E9", "'7429 is prime' in the closed-book run A as well; the closed baseline is right only in the repeat run (baseline instability)."), 19: ("E1", "Gets LCM = 336 (wrong), concludes LCM x HCF is not the product."),
 20: ("E3", "Repeat run: gives the zeroes only, no coefficient relationship (key asks for both). Broken in the repeat run only."), 21: ("E1", "Sign slip: sum of zeroes 4 gives x^2 + 4x + 1. Gold chunk not in top 3."),
 22: ("E4", "Compares the coefficient ratios wrongly and says the lines intersect (key parallel)."), 23: ("E4", "Notes the second equation is a multiple of the first, then concludes inconsistent (key consistent)."),
 24: ("E1", "Repeat run: solves to x = 3, y = 0 (key 2, 2). Broken in the repeat run only."), 25: ("E5", "2x + 3y - 10 = 0 is parallel to the given line; the question asks for an intersecting one."),
 26: ("E4", "Says the equation is quadratic; it simplifies to a linear one."), 27: ("E4", "Says not quadratic; it simplifies to a quadratic. Gold chunk not in top 3."),
 28: ("E1", "(iii) common difference 2/3 instead of 4/3. Gold chunk not in top 3."), 29: ("E11", "Response restates the exercise 'The 17th term of an AP exceeds its 10th term by 7' and answers 7: the sentence is printed in a retrieved exercise list, which has no solution."),
 30: ("E11", "States the converse of the basic proportionality theorem instead of the theorem; the converse is the neighbouring theorem in the chapter. Passage link is likely but not checked."),
 31: ("E3", "Body gives all three distances; final line only (iii). Broken in run A only."), 32: ("E1", "Answers (0, 9); key (-7, 0). Gold chunk not in top 3."), 33: ("E1", "Trisection points (2, -1), (-1, -2) vs key (2, -5/3), (0, -7/3). Gold chunk not in top 3."),
 34: ("E4", "Computes 7/25 on both sides in the body, then final line says 'not true'."), 35: ("E3", "Repeat run: final line gives only part (ii). Broken in the repeat run only."),
 36: ("E8", "CH8_Q013: the key (B = 15) does not match the question text as stored (see key_audit.md); the closed-book answer B = 26.565 was labelled correct by precedent, the RAG answer ends with a derivation. Grading depends on the key decision."),
 37: ("E3", "Final line gives only the last item ('True. cot A not defined at 0'); body lists all five."), 38: ("E1", "10 sqrt(3) instead of 10 m. Cause not visible."),
 39: ("E1", "8 sqrt(3)/3 (the standing part) instead of 8 sqrt(3): forgets to add the broken part. Broken in run A only."), 40: ("E1", "75(1 - 1/sqrt(3)) instead of 75(sqrt(3) - 1): ratio of distances inverted. Broken in run A only."),
 41: ("E7", "Says the time cannot be determined (run A); unfinished derivation (run A2).")}
rows = []
for i, x in enumerate(o):
    cat, note = codes[i]
    st = "both runs" if x["broken_in_A"] and x["broken_in_A2"] else ("run A only" if x["broken_in_A"] else "repeat run (A2) only")
    rows.append(dict(question_id=x["question_id"], chapter=int(x["question_id"].split("CH")[1].split("_")[0]), broken_in=st, reference_answer=x["reference"],
                     closed_book_final_answer_A=x["closed_final_A"], rag3_final_answer_A=x["rag_final_A"], rag3_final_answer_A2=x["rag_final_A2"],
                     gold_chunk_in_top3=x["gold_in_top3_A"], gold_rank=x["gold_rank_A"], category=cat, category_meaning=CAT[cat], cause_note=note,
                     read_what="first ~500 characters of the run-A RAG response plus the final answers of both runs and both closed-book/RAG final lines (not every full response)",
                     coded_by="coded by the agent, needs a second coder"))
w = csv.DictWriter(open("error_analysis.csv", "w", newline="", encoding="utf-8-sig"), fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
import collections
print(collections.Counter(r["category"] for r in rows)); print("gold in top3:", collections.Counter(r["gold_chunk_in_top3"] for r in rows))
allr = [r for r in csv.DictReader(open("results_v2/eval_v2_annotated.csv", encoding="utf-8-sig")) if r["model"] == "qwen3-ncert-base" and r["condition"] == "rag_k3"]
print("gold in top3 over all 210 (run A, RAG-3):", collections.Counter(r["gold_in_top_k"] for r in allr))
