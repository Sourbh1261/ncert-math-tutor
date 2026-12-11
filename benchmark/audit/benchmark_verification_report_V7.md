# Benchmark verification — NCERT Class 10 Mathematics, 210 questions (V6 → V7)

Checked: 4 Nov 2026. Files: the three V6 CSVs and `benchmark_audit_report_V6.md`, compared cell by cell with V5. This report supersedes the V6 audit; Section 6 lists where the V6 audit was wrong.

## 1. Bottom line

- **The answer keys are correct.** All 210 were re-solved independently (statistics and mensuration recomputed exactly). No key is wrong for the question as written.
- **The files are internally consistent.** Core = experiment = distractor file on every shared cell; V5 → V6 changed only the intended cells.
- **One real error was left in V6, and is fixed in V7:** CH8_Q013's question was corrected in V6, but its gold evidence and oracle context still had the old wrong text, so they contradicted the question.
- **One design fact must change how the paper describes the Oracle condition:** only 54 of the 210 gold passages teach the method or concept. For 124 the "gold evidence" is the question itself, restated with a section label. For the other 32 it is the textbook's exercise list. Section 4 gives the exact wording to use.

## 2. What passed

| Check | Result |
|---|---|
| Rows, IDs | 210 rows, 210 unique IDs, exactly 15 per chapter, Q001–Q015 with no gaps |
| Blank required fields | 0 |
| Encoding / stray whitespace / mojibake | 0 |
| Core vs experiment, shared columns | identical, same row order |
| Distractor file vs experiment file | identical on all 13 columns; same 84 IDs |
| Non-eligible rows carrying distractor data | 0 of 126 |
| V5 → V6 changes | only CH8_Q013 question and CH9_Q009 answer / reference answer / reference solution |
| Answer keys | 210 / 210 correct for the text as written (independent re-solution) |
| MCQ answers | every letter is a listed option and is correct |
| `answer` = `reference_answer` | 210 / 210 |
| Gold chunk IDs | all from the question's own chapter |
| Page numbers | all numeric; printed − PDF page is a constant offset in every chapter (2 exceptions, Section 5) |
| Distractors | all 84 same chapter; 78 equal the donor question's text exactly; 6 are Chapter 9 textbook worked examples; none contains the target's answer; none overlaps the gold chunk |
| Oracle passages containing the answer | none, except where the answer words are part of the question (e.g. "parallel or coincident") or the concept passage states the fact asked |
| Figure questions | 15 (Ch 9: Q001, Q011, Q014; Ch 10: Q005, Q011–Q013; Ch 11: Q008–Q010; Ch 12: Q006, Q009, Q012, Q013; Ch 14: Q011); each was solved from the text alone |

## 3. Fixed in V7

Every change is listed below; nothing else differs from V6 (checked by a cell-by-cell diff).

| Item | Problem | V7 fix |
|---|---|---|
| CH8_Q013 | V6 fixed the question to √3 and 1/√3, but `gold_evidence_text` and `oracle_context` still said tan(A+B) = 3, tan(A−B) = 1/3 | Both now match the question |
| CH8_Q009 | Question said tan A = 1/3; NCERT Ex 8.1 Q9 has 1/√3 (a lost √) | Restored in question, evidence and oracle, and in CH8_Q015's distractor (its donor). Key unchanged: (i) 1, (ii) 0 hold for any tan A because A + C = 90° |
| CH2_Q011 | "sum 0 and product 5"; NCERT Ex 2.2 Q2(iii) is "0, √5" (a lost √), so "verified against NCERT Answers" was not true for this row | Restored to √5, key x² + √5; CH2_Q015's distractor (its donor) updated |
| CH2_Q015 | Key read "alphabeta = c/a" | "alpha*beta = c/a" |
| 7 type labels | CH8_Q005 (computation) and CH10_Q001, CH10_Q002 (concept / fill-in) were labelled `proof`; CH8_Q006 ("show that A = B") was not; CH8_Q010, CH13_Q005, CH14_Q015 were labelled `true_false` / `mcq` but are numerical | Relabelled. There are now **9 proof questions**: CH6_Q002, Q003, Q004, Q006; CH8_Q006; CH10_Q007, Q008, Q011, Q012 |
| 4 difficulty labels | "Hard" followed the wrong proof labels, e.g. "How many tangents can a circle have?" was Hard | CH10_Q001, CH10_Q002 → Easy; CH8_Q005 → Medium; CH8_Q006 → Hard |
| CH2_Q001–Q003, Q015 | Concept questions from the chapter text were labelled `exercise`, verified against Answers/Hints | `summary` (chapter text), verified against the chapter PDF. Totals: **193 exercise, 17 chapter-text** |
| 78 distractor reasons | Called the distractor an "NCERT passage"; it is another benchmark question | Reworded to "NCERT question" (one reason also lost a claim about irrational numbers that the text does not contain) |
| New column `gold_evidence_kind` | — | `method_passage` (54), `restated_question` (124), `exercise_text` (32) |
| New column `release_note` | — | Notes on CH2_Q011, CH8_Q009, CH8_Q013, CH9_Q009 (text the models saw), CH3_Q001/Q002 (page check), CH7_Q008 (chunk) |

**Effect on your results: none.** The evaluation used the V5 text. For CH2_Q011, CH8_Q009 and CH8_Q013 every answer was graded against the correct answer for the wording the model saw, and the CH9_Q009 grading already used 50/3 m. Say this in one sentence in the paper (Section 7).

## 4. What the gold evidence actually is — the paper must describe this

| `gold_evidence_kind` | Count | What the model sees in the Oracle condition | Example |
|---|---|---|---|
| `method_passage` | 54 | A passage that teaches the method or states the concept (often a plain-text rewrite of the textbook statement) | CH5: "the nth term is a_n = a + (n − 1)d"; CH4: discriminant rule |
| `restated_question` | 124 | "NCERT Class 10 Mathematics, Exercise X: " + the question itself | CH1_Q001: "…Exercise 1.1(1)(i-v): Express 140 as a product of its prime factors." |
| `exercise_text` | 32 | The textbook's exercise list around the question (CH7_Q008's chunk does not even include its own question) | CH1_Q009–Q015 |

By chapter, method passages are concentrated in Chapters 4, 5 and 13 (12, 12 and 11); Chapters 1, 8, 9, 11 and 12 have none. Among the 41 wrong-method questions, the "gold" context is a restated question in 25 cases, exercise text in 4, and a method passage in 12.

What this means for the paper:
- The **Oracle** condition tests "correct evidence" for 54 questions only. For the other 156 it shows the model its own question again. The result "even the gold page does not help (−3.3 points)" cannot be presented as "correct evidence does not help".
- **Oracle + Distractor** on the 41-item subset mostly means "the question, plus a different same-chapter question". So even a high score here would show only that the model is not confused by another question in its context, not that it rejects a passage teaching a wrong method. (The 3-seed results already show the seed-42 87.8% is not robust.)
- **The RAG-1/3/5 conditions are unaffected.** They use real retrieved textbook chunks, so the main finding (retrieval lowers the untrained model's accuracy by up to 11 points) stands.
- **No new GPU runs are needed.** Re-compute the Oracle and Oracle+Distractor columns on the 54 `method_passage` questions from the graded CSVs you already have, and report both.

## 5. Still open (needs you or a second person)

1. **CH3_Q001 and CH3_Q002 evidence page.** PDF page 7 vs printed page 31, but Chapter 3's offset is 23 everywhere else. One of the two numbers is off by one; check the PDF.
2. **Second annotator for the 41 wrong-method labels.** On my reading, 9 are doubtful, because the target is a definition with no method to get wrong, or the distractor uses the same method:
   CH2_Q001, CH2_Q015, CH3_Q015 (both use the ratio test), CH5_Q004 and CH5_Q010 (both use a + (n−1)d), CH6_Q007, CH7_Q015 (distractor uses the distance formula being asked for), CH8_Q010 (both use Pythagoras and ratio definitions), CH10_Q001.
3. **Reference solutions are not solutions.** 170 are templates ("Follow the NCERT method… final result: X"), 39 repeat the key ("NCERT-verified conclusion: …"), and 1 is a worked solution (CH9_Q009). Call the benchmark *answer-verified*, and don't use this column as worked solutions.
4. **`source_section` mixes two meanings.** Sometimes it is the question's exercise (e.g. "Exercise 1.1(2)"), sometimes the section of its gold passage (e.g. CH13 exercise questions labelled "13.5 Summary", CH4_Q014/Q015 labelled "4.6 …", which are Exercise 4.3 Q1). Describe it as "textbook section of the question or of its source context", or don't cite section numbers per question.
5. **Cosmetic text artefacts the models saw:** blanks shown as " ." in CH6_Q001 and CH14_Q001; flattened tables in Chapter 13 (e.g. "Daily pocket 11 - 13 … allowance (in Rs.)"); the CH6_Q004 reference proof names the similar triangles in the wrong vertex order, but its ratio and conclusion are right. These are left unchanged so the release matches what was evaluated.
6. **NCERT copyright** before publishing passage and question text (unchanged from V6).

## 6. Corrections to the V6 audit report

| V6 audit said | Actually |
|---|---|
| "Oracle context identical to the question: 0" | True only because of the "NCERT Class 10 Mathematics, …:" prefix; 124 oracle contexts are the question restated |
| 197 exercise / 13 summary questions | 193 / 17 (CH2_Q001–Q003, Q015 are chapter-text questions) |
| "164 placeholders; the other 46 are short conclusions" | 170 templates, 39 conclusions repeating the key, 1 worked solution |
| CH8_Q013 fixed | Question fixed; gold evidence and oracle were not (fixed in V7) |
| "11 proof questions" | 9 after relabelling |

## 7. Text for the paper (IEEE LaTeX, paste over the current sentences)

**Benchmark subsection (replace the whole paragraph):**

```latex
\subsection{Benchmark}
The benchmark has 210 questions from the 14 chapters of the NCERT Class~10
mathematics textbook (2026--27 reprint), 15 per chapter: 193 exercise
questions, whose answers were checked against the NCERT Answers, and 17
concept questions from the chapter text, checked against the chapter. We
also re-solved every question independently. Each question has page-level
provenance and an annotated source context, which is the Oracle passage.
For 54 questions this context is a passage that teaches the required
method or concept; for the other 156 it is the exercise text itself (124
restate the question with its section label and 32 are the textbook's
exercise list). Of the 84 questions with a distractor (six per chapter),
78 receive the text of another benchmark question from the same chapter
(41 needing a different method, 31 related but insufficient, and 6
others), and six receive a textbook worked example. Fifteen questions
refer to a figure; their text gives all the numbers needed. Training
uses a different book (NCERT Exemplar), and an n-gram check found no
duplicated questions.
```

**Conditions:** replace `the gold page only (Oracle)` with `the annotated source context only (Oracle)`, and `the gold page plus the distractor (Oracle+Distr.)` with `the source context plus the distractor (Oracle+Distr.)`.

**Grading paragraph, add one sentence:** `Three questions were restored to the exact NCERT wording after evaluation (CH2\_Q011, CH8\_Q009, CH8\_Q013); each answer was graded against the correct answer for the wording the model saw.`

**RQ1, replace "Even the gold page does not help ($-3.3$ points, $p=0.38$).":**
`Giving the model the question's annotated source context does not help either ($-Y$ points, $p=\ldots$), but for most questions this context is the exercise text rather than a method passage (Section~\ref{sec:eval}); on the 54 questions with a method passage, the change is X points.` (fill Y and X from the corrected grades; the 4 Nov grading fixes moved the Base oracle score from 69.0 to 68.6).

**Introduction, replace "Even the correct page did not help.":** `Even the question's own textbook context did not help.`

**RQ3:** call the subset "the 41 questions whose distractor is a same-chapter question requiring a different method" (not "a page teaching the wrong method"), and say that the distractor is another question, so the subset tests resistance to a competing question in the context, not rejection of a passage that teaches a wrong method. Report the subset with the 3-seed mean ± SD.

**Abstract and contributions:** never say "a page teaching the wrong method". Replace "with gold textbook evidence … 41 of which teach a same-chapter wrong method" with "with verified answers, page-level provenance, an annotated source context for each question, and 84 same-chapter distractors, 41 of which are questions requiring a different method".

**Robustness:** either recompute without the 9 relabelled proof questions, or write "excluding the 11 items labelled as proofs in the evaluated version".

**Difficulty:** if you report it, use Easy 62, Medium 138, Hard 10, and call the labels heuristic. Otherwise leave it out.

## 8. Files to release

`benchmark_ch1_14_210q_core_FINAL_V7.csv`, `benchmark_ch1_14_210q_experiment_FINAL_V7.csv`, `benchmark_ch1_14_distractors_84q_FINAL_V7.csv`, this report, and `leakage_check.csv`. Keep V5, because it is the exact file every run used.
