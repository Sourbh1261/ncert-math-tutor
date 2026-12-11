# Audit of the 210 benchmark reference answers (2026-11-29)

Benchmark file: `benchmark/benchmark_ch1_14_210q_experiment_FINAL_V5.csv` (the file used by every run; not modified).
Method: keys were recomputed from the question text by code, without using any model answer. Scripts (CPU only, read-only): `key_audit_check.py` (111 numeric components: arithmetic, LCM/HCF, arithmetic progressions, coordinate geometry, heights and distances, circle areas, surface areas and volumes, means and modes from the grouped tables) and `key_audit_check2.py` (68 algebraic, classification and probability keys with sympy: zeroes, quadratic polynomials from sum and product, linear-system classification and solutions, quadratic or not, roots, trigonometric values and identities, probabilities).
Together they cover 155 of the 210 questions.

## Keys that disagree with the benchmark CSV: 2 (both already confirmed by you)

| Question | Key in the CSV | Recomputed | Note |
|---|---|---|---|
| CH8_Q013 | A = 45 degrees; B = 15 degrees | A = 45 degrees; B = 26.565 degrees (atan 3 = 71.565, atan 1/3 = 18.435) | **The question text was altered, the key is the NCERT answer to the original question.** The index chunk `C10_MATH_CH8_c0047` (extracted from the NCERT PDF in `pdfs/`) reads "tan (A + B) = 3 and tan (A − B) = 1 3". The same extraction loses every square-root sign in Chapter 8: in `C10_MATH_CH8_c0034` "AD = 3 a" stands for AD = sqrt(3)a, and "tan 30° = BD/AD = 1 3" stands for 1/sqrt(3); no chunk in Chapter 8 contains a "√" character. The original NCERT question is tan(A+B) = sqrt(3), tan(A−B) = 1/sqrt(3), whose answer is A = 45, B = 15 (this is my knowledge of the textbook; I could not render the PDF page here because no PDF library is installed, so please confirm against the printed book). The stored text asks a different question. |
| CH9_Q009 | (16*sqrt(3)/3) m = 9.24 m | 50/3 m = 16.67 m | Building height = (50 / tan 60) * tan 30 = 50/3. The index text (`C10_MATH_CH9_c0027` and `c0028`) matches the question, so this is a key error, not a text error. 16*sqrt(3)/3 is the answer to no version of this question that I could find. |

Questions affected downstream (to be handled only after your confirmation): every graded answer to CH8_Q013 and CH9_Q009 in every run, and the CH8_Q013 answers labelled correct for "B = 26.565" under the old key (they are consistent with the text as stored, inconsistent with the key; at least three such answers are in `known_all.json` labelled c).

## Keys that could not be checked by script: 55 questions

Checked by hand against the question text and NCERT (no disagreement found): CH1_Q001, Q002 (prime factorisations 2^2*5*7 and 2^2*3*13), CH5_Q002, Q003, Q005, Q008, Q012, Q014 (AP terms, first terms and differences, missing terms, membership), CH7_Q005 (quadrilateral types), CH8_Q009, Q015 (identities), CH9_Q015 (3 s), CH10_Q005, Q006 (angles; 70 and 50), CH11_Q005, Q014, Q015, CH12_Q005, CH14_Q004, Q006.
Not checkable by script and checked only by reading (proofs, definitions, theorems, statements, true/false and fill-in questions): CH1_Q013, Q014, CH2_Q001, Q002, Q003, Q015, CH6_Q001 to Q004, Q006 to Q015, CH7_Q015, CH8_Q006, Q014, CH10_Q001, Q002, Q007, Q008, Q011, Q012, Q014, Q015, CH14_Q001 to Q003. About 30 of the 55 are of this last kind. The checking of those is a reading by me and not an independent verification.

## Not an error but worth knowing

* CH3_Q009 as stored, (4/3)x + (2/3)y = 8, is the line 2x + y = 12, which intersects 2x + 3y = 12 at (6, 0). The key "Consistent" is correct.
* CH11_Q013 states sqrt(3) = 1.7; the key 162.68 uses it; an answer with sqrt(3) = 1.732 gives about 161.9 and is not the key value (see `tolerance_rule_proposal.md`).
* The key for CH12_Q004 (332.5) and several others rely on pi = 22/7; answers with pi = 3.14 differ by 0.05 %.
