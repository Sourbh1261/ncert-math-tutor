# paper_final_ieee.tex (27 Nov version) against the final numbers

Read-only check, 2026-11-30. `paper_final_ieee.tex` was not edited, and no paper text is drafted here.

**Sources of the "final" column**
* **F#** = row number in `FINAL_NUMBERS.md`.
* **TFL** = `paper_tests_final_labels/` (the paper's own tables T0–T16 recomputed on `known_all.json`; see its README.txt).
* **PX** = `paper_tests_final_labels/paper_extra_numbers_stored_vs_final.txt`.
* **Reproduction check:** the same scripts on the stored labels reproduce every old value in the paper (stored column of PX), so the old and final columns are like for like.
* **Tests:** where FINAL_NUMBERS and a TFL table both give a test, the two differ in the last digit of a CI (different random-number streams). FINAL_NUMBERS wins.
* **"Changed by more than 0.5" (Chg)** compares the point value (accuracy or difference), in percentage points. Y = more than 0.5, n = 0.5 or less, "p" = only a p value or CI moved.

## 1. Number-by-number comparison

| Line | Where | What | Paper | Final | Chg | Source |
|---|---|---|---|---|---|---|
| 30 | Abstract | RAG-3 minus closed, greedy | −10.5 | −11.0 (stored greedy run); −9.8 if the two greedy runs are averaged | n (0.5); the two-run version is Y (0.7) | F2, F3 |
| 31 | Abstract | Oracle passage minus closed, greedy | −3.3 | −3.8 | n (0.5) | PX |
| 32 | Abstract | 1.7B no-think closed → thinking (3 seeds) | 71.4 → 89.4 | 71.9 → 89.5 (two-run greedy mean 70.5) | n / n | F23, F27 |
| 33 | Abstract | 0.6B no-think → thinking, closed | 27.1 → 64.8 | 27.1 → 65.2 | n / n (0.4) | TFL T15 §1 |
| 34-35 | Abstract | 0.6B and 1.7B "thinking was the only change that helped"; "no gain with retrieval" | text | H3 −3.7, S2 −0.8; no secondary test survives Holm | wording holds | F4, F8 |
| 36 | Abstract | Thinking about 2.8× slower | 2.8 | 2.8 (25.2 s / 9.0 s, T14 §5, unchanged) | n | TFL T14 §5, not in FINAL_NUMBERS |
| 248 | Table 1 | 1.7B closed: greedy / T=0.6 / thinking 3 seeds | 71.4 / 67.1 / 89.4 ± 1.0 | 71.9 / 67.1 / 89.5 ± 1.3 | n / n / n (SD +0.3) | F23, F25, F27 |
| 249 | Table 1 | RAG-1: greedy / thinking | 63.8 / 85.2 | 63.8 / 85.2 | n | TFL T0, T14 |
| 250 | Table 1 | RAG-3: greedy / T=0.6 / thinking 3 seeds | 61.0 / 61.0 / 85.9 ± 5.0 | 61.0 / 61.0 / 85.9 ± 4.8 | n | F23, F25, F27 |
| 251 | Table 1 | RAG-5: greedy / thinking | 60.5 / 86.7 | 60.5 / 86.2 | n / n (0.5) | TFL T0, T14 |
| 252 | Table 1 | Oracle passage, greedy | 68.1 | 68.1 | n | TFL T0 |
| 253 | Table 1 | Recitation: greedy / thinking | 68.1 / 82.4 | 67.6 / 82.4 | n (0.5) / n | TFL T14 §1 |
| 256 | Table 1 | 0.6B closed: greedy / thinking | 27.1 / 64.8 | 27.1 / 65.2 | n | TFL T15 §1 |
| 257 | Table 1 | 0.6B RAG-3: greedy / thinking | 21.9 / 61.9 | 21.9 / 61.9 | n | TFL T15 §1 |
| 272 | Table 2 | H1 thinking (3 seeds) minus greedy | +17.9 [+12.4, +23.5] p<.001 | +17.6 [+12.2, +23.0] p .0001, Holm .0004 | n | F1 |
| 273 | Table 2 | Think minus no-think, both T=0.6 (seed 42) | +21.9 [+16.2, +28.1] | +21.4 [+15.7, +27.6] (3-seed version +22.4) | n (0.5) | TFL T15 §3 |
| 274 | Table 2 | H2 RAG-3 minus closed, greedy | −10.5 [−17.1, −3.8] p .006 | −11.0 [−17.1, −4.8] p .0011, Holm .0033 | n (0.5) | F2 |
| 275 | Table 2 | RAG-1 minus closed, greedy | −7.6 [−13.3, −1.9] p .01 | −8.1 [−13.8, −2.4] p .0085 | n (0.5) | TFL T9 §A |
| 276 | Table 2 | RAG-5 minus closed, greedy | −11.0 [−17.1, −4.8] p<.001 | −11.4 [−17.6, −5.2] p .0004 | n | TFL T9 §A |
| 277 | Table 2 | RAG-3 minus closed, no-think T=0.6 | −6.2 [−12.9, +0.5] p .10 | −6.2 [−12.9, +0.5] p .0977 | n | TFL T15 §3 |
| 278 | Table 2 | Oracle minus closed, greedy | −3.3 [−10.0, +2.9] p .38 | −3.8 [−10.5, +2.4] p .30 | n (0.5) | PX |
| 279 | Table 2 | H3 RAG-3 minus closed, thinking | −3.5 [−6.3, −0.6] p .025 | −3.7 [−6.5, −0.8] p .0198, Holm .0198 | n | F4 |
| 280 | Table 2 | RAG-1 minus closed, thinking (seed 42) | −3.8 [−8.1, +0.5] p .13 | −3.3 [−7.6, +1.0] p .185 | n (0.5) | PX |
| 281 | Table 2 | RAG-5 minus closed, thinking (seed 42) | −2.4 [−7.1, +1.9] p .40 | −2.4 [−6.7, +1.9] p .404 | n | PX |
| 282 | Table 2 | Recite minus closed, thinking | −6.7 [−11.9, −1.9] p .02 | −6.2 [−11.4, −1.4] p .0219 | n (0.5) | TFL T14 §2 |
| 284 | Table 2 | 0.6B think minus no-think, closed | +37.6 [+30.0, +45.2] | +38.1 [+31.0, +45.2] | n (0.5) | TFL T15 §4 |
| 285 | Table 2 | 0.6B RAG-3 minus closed, no-think | −5.2 [−10.5, −0.5] p .05 | −5.2 [−10.0, −0.5] p .0532 | n | TFL T15 §4 |
| 286 | Table 2 | 0.6B RAG-3 minus closed, thinking | −2.9 [−8.6, +2.9] p .40 | −3.3 [−9.0, +1.9] p .334 | n (0.4) | TFL T15 §4 |
| 294 | Results | 1.7B closed, RAG-1/3/5 | 71.4; 63.8, 61.0, 60.5 | 71.9; 63.8, 61.0, 60.5 | n (0.5) | F23, TFL T0 |
| 297-298 | Results | 157 questions with source chunk retrieved: with / without passages | 59.9 / 70.7 | 59.9 / 71.3 | **Y** (0.6) | PX |
| 298-299 | Results | 48 questions where it was missed: with / without | 60.4 / 72.9 | 60.4 / 72.9 | n | PX |
| 300 | Results | Oracle vs closed | 68.1 vs 71.4 | 68.1 vs 71.9 | n (0.5) | PX |
| 301-303 | Results | Distractor −6.0 and oracle+distractor −7.1 (84 questions); "none significant" | −6.0, −7.1 | −6.0 (p .31), −7.1 (p .18) | n | PX |
| 307 | Results | Thinking closed, seeds listed | 89.0, 88.6, 90.5; mean 89.4; gain 17.9 | 88.6, 89.0, 91.0 (seeds 42, 7, 13); mean 89.5; gain 17.6 | n (each seed ≤ 0.5) | F27, F1 |
| 307-308 | Results | H1 adjusted p | <.001 | .0004 | p | F1 |
| 310 | Results | Thinking ahead of same-temperature no-think | 21.9 points | 21.4 (seed 42) | n (0.5) | TFL T15 §3 |
| 312-313 | Results | Mean tokens without thinking in the sampled run; answers reaching 1,024 | 291; 4 of 420 | 290.8 (closed book only); 4 of 420 | n | PX; A3 §5 (not in FINAL_NUMBERS) |
| 314 | Results | "A larger limit could therefore have changed at most four answers" | claim | Now tested directly: C (7,168 tokens) minus B (1,024), 3-seed mean: closed +1.1 [−2.2, +4.6] p .58; RAG-3 +0.2 [−2.7, +3.0] | claim superseded | F29 |
| 317 | Results | Thinking RAG-3 by seed | 91.0, 85.7, 81.0 | 91.0, 85.2, 81.4 | n (0.5, 0.4) | F27 |
| 318-319 | Results | Pooled change; adjusted p | −3.5; .025 | −3.7; .0198 | n; p | F4 |
| 320-321 | Results | SD of seeds, RAG-3 vs closed | 5.0 vs 1.0 | 4.8 vs 1.3 | n | F27 |
| 323 | Results | Recite cost with thinking | 6.7 | 6.2 | n (0.5) | TFL T14 §2 |
| 323-325 | Results | Recitation reused a number: 83 of 210; on the 114 that did not: −1.8 and −5.3 | 83; −1.8, −5.3 | The T14 audit says **96** leaky (not 83), and 114 clean (83 + 114 ≠ 210). Clean-subset differences: −2.6 [−10.5, +5.3] and −4.4 [−10.5, +1.8] | **Y** (0.8 and 0.9); 83 vs 96 is a mismatch under any labels | TFL T14 §4 (not in FINAL_NUMBERS) |
| 330, 350 | Table 3, text | Number of questions RAG-3 broke (greedy, no thinking) | 36 | 36 on the stored run (F30). FINAL_NUMBERS rows 44-45 use the union of two greedy runs, **42**. | n; **different sets** | F30, F44 |
| 338-345 | Table 3 | Categories 16 / 8 / 5 / 4 / 2 / 1; source chunk retrieved 29 of 36 | as listed | 29 of 36 reproduces (PX-type check: final 29). The categories have **no source** in FINAL_NUMBERS: its taxonomy is E1…E11 on 42 questions (18, 6, 6, 4, 3, 5 others) and does not map one-to-one. | categories: unsourced | F44-45 |
| 352-353 | Text | "only four final answers contained a number from the passages" | 4 | FINAL_NUMBERS: 3 of 42 "content taken from a passage" (different set) | unsourced | F44 |
| 362-363 | Text | Thinking, three seeds: 47 broken; 12 incomplete final line; 10 ran out of thinking | 47; 12; 10 | Transition table D: 46 correct→wrong (pooled); the 12 and 10 are not reproduced anywhere (12 is the count of unfinished rows for RAG-3 overall, a different quantity) | **Y** for 47 vs 46 (1); 12 and 10 unsourced | F30, F31 |
| 370 | Text | "we did not test a neutral wording" | claim | Tested: S2 −0.8 [−3.5, +1.9] p .64; S5 +3.8 [−0.0, +7.8], Holm .23; Rule 1 did not fire | claim superseded | F8, F11, F12 |
| 383 | Table 4 | Perturbed set, original numbers, no-think closed | 82.1; Δ +1.5 [−4.5, +9.0] | 83.6; Δ 0.0 [−7.5, +7.5] | **Y** (1.5) | TFL T16 §1 |
| 384-386 | Table 4 | Other three rows | 71.6/73.1; 95.5/97.0; 95.5/95.5 | unchanged | n | TFL T16 §1 |
| 393-394 | Text | Thinking gain on original and changed sets | 13.4 on both (p .005, .013) | original +11.9 [+4.5, +20.9] p .0089; changed +13.4 p .0131 | **Y** (1.5) | TFL T16 §2 |
| 394-395 | Text | Retrieval cost without thinking: 7 of 67 (10.4) on both | 7 of 67, −10.4 on both | original −11.9 (3 gained, 11 lost); changed −10.4 (5 gained, 12 lost) | **Y** (1.5) | TFL T16 §2 |
| 395-396 | Text | 34 answers not fully correct on the changed set, 2 repeated the original answer | 34; 2 | Not reproduced | unsourced | none |
| 414 | Table 5 | Plain SFT, 3 seeds: closed / RAG-1 / RAG-3 / RAG-5 | 64.9±1.5 / 60.0±1.6 / 60.2±2.0 / 55.2±3.6 | 64.8±1.7 / 60.2±1.8 / 60.0±2.2 / 54.9±3.3 | n | PX |
| 413 | Table 5 | Untrained | 71.4 / 63.8 / 61.0 / 60.5 | 71.9 / 63.8 / 61.0 / 60.5 | n (0.5) | TFL T0 |
| 415 | Table 5 | Plain SFT 4 epochs | 65.2 / 61.4 / 59.5 / 55.7 | unchanged | n | TFL T13 |
| 416 | Table 5 | Passage SFT (No-labels), 3 seeds | 65.2±1.3 / 66.2±1.7 / 66.3±3.0 / 66.5±2.9 | 65.1±1.4 / 66.0±1.7 / 66.2±2.9 / 66.3±2.9 | n | PX |
| 419-421 | Table 5 | Llama rows | 42.9, 43.3, 37.6, 38.6; 38.6, 35.2, 30.0, 26.7; 39.0, 39.0, 39.5, 38.6 | unchanged (T12 identical) | n | TFL T12 |
| 427 | Text | Plain SFT retrieval effect, RAG-1/3/5 | −6.5 (p .001) | −6.4 (p .0012) | n | TFL T9 §A |
| 429 | Text | Passage SFT retrieval effect | +1.1 (p .50) | +1.1 (p .494) | n | TFL T9 §A |
| 429-430 | Text | H4 | +7.6 [+3.2, +12.1], adj. p .006 | +7.5 [+3.1, +12.2], Holm p .0033 | n; p | F5 |
| 431 | Text | Step-matched Plain SFT retrieval effect | −6.3 (p .02) | −6.3 (p .0207) | n | TFL T13 |
| 431-432 | Text | Trails Passage SFT by | 10.2 (p .002) | 9.8 [+3.7, +16.0] (p .0027) | n (0.4) | TFL T13 |
| 432 | Text | Llama difference | 7.9 (p .04) | unchanged | n | TFL T12 |
| 436-437 | Text | Fine-tuning costs about 6 points closed book (p .04) | ≈6 (p .04) | No-labels closed minus untrained closed −6.8 (p .0218); Plain SFT −7.1 (p .0082); stored values −6.2 and −6.5 | **Y** (0.6) | PX |
| 452-456 | Table 6 | Accuracies | 71.4; 61.0; 66.3; 89.4; 85.9 | 71.9; 61.0; 66.2; 89.5; 85.9 | n (0.5 max) | F23, F27, PX |
| 452-456 | Table 6 | Times per answer: 9.0, 5.4, 25.2, 28.4 s | as listed | unchanged (measured) | n | TFL T14 §5; **not in FINAL_NUMBERS** |
| 470-473 | Figure | Post-hoc truncation points and no-think line | (256, 1.4) … (4096, 84.3), (7168, 89.0); line 71.4 | identical except 7,168 = 88.6 and line = 71.9 | n (0.4, 0.5) | PX |
| 481-483 | Text | 25.2 s vs 9.0 s, factor 2.8; about 1,560 tokens per answer; about 62 tokens per second | as listed | 1,560 tokens and 25.2 s reproduce (T14 §5); the 62 tokens/s figure was not re-derived | n | TFL T14 §5; not in FINAL_NUMBERS |
| 484-486 | Text | "Thinking passes the no-thinking model only once the budget exceeds roughly 2,000 to 3,000 tokens" | claim | **Contradicted by the separate forced-budget runs** (F32): closed-book thinking is 84.8 at 1,024, 87.6 at 2,048, 88.1 at 4,096, against 71.9 without thinking. The figure's post-hoc truncation gives 54.3 at 1,024 and 69.0 at 2,048. | claim superseded | F32-35 |
| 507-508 | Limitations | "we did not rerun with equal limits" | claim | Done: C (no thinking, 7,168 tokens) is 68.3 (3 seeds) | claim superseded | F26, F29 |
| 513 | Limitations | "The budget curve is a truncation analysis" | claim | Separate forced runs now exist | claim superseded | F32-35 |
| 509 | Limitations | "RAG-1, RAG-5, recitation, oracle … run with one seed" | claim | Still true; the random-chunk and neutral-prompt controls now have 3 seeds | n | F8-11 |

## 2. Claims with no source in FINAL_NUMBERS.md

| Line | Claim | Status |
|---|---|---|
| 120 | 193 exercise questions checked against the NCERT answer key, 17 concept questions checked against the chapter text | No source in the project. It comes from the benchmark build. `benchmark_audit_report_V6.md` and `benchmark_verification_report_V7.md` may cover it; check them. |
| 122-124 | "We also solved every question again independently and corrected the few keys that did not match" (the "all keys independently verified" claim) | No source in FINAL_NUMBERS. After this paper version, two V5 keys were corrected (CH9_Q009, CH8_Q013, F48) and a PDF extraction defect was found (F49). The CH8–CH12 printed-book check is still pending (34 items). I would not leave the wording unqualified. |
| 125 | 54 questions whose passage teaches the method | Supported (F47). The same report says 124 are the question restated and 32 the exercise list. |
| 130-138 | 67 changed-number questions; answer differs in 66; category changes in 5; template acceptance rule | The 67 are in `benchmark/benchmark_perturbed_v1.csv`; "66 of 67" and "5" are not computed anywhere in the package. |
| 161-163 | 727 chunks; source chunk in top 1/3/5 for 61/77/86% | T11 §A gives 61.0 / 76.6 / 86.3, on the 205 questions that have a gold chunk. T6 gives 59.5 / 74.8 / 84.3 on all 210. The paper mixes the two bases. Not in FINAL_NUMBERS. A clean index (721 chunks) now exists (F42). |
| 173-182 | 245 Exemplar problems; 47 solutions written with the answer as a hint; 31 / 123 / 124 optimiser steps; 980 examples | Not in FINAL_NUMBERS. See the training scripts and `train_*.jsonl`. |
| 187-208 | QLoRA settings table | Not in FINAL_NUMBERS (see `finetune_qlora.py`). |
| 216-218 | "A separate blind re-grade of 70 randomly chosen thinking answers agreed with the stored labels on 66 (94%)" | **No source in the package.** FINAL_NUMBERS row 52 records AI-assisted grading with no human grader and no agreement statistic. The blind sheets in `paper_tests/T2_*` have not been graded by the author, so no kappa exists. The labels have also changed since (62 of 33,222 stored labels differ). |
| 219-221 | AUTHOR comment placeholder for a human check | Still open. |
| 119-121 | The 15 questions per chapter selection method (AUTHOR comment) | Still open (the "items only the author can supply" list in FINAL_NUMBERS). |
| 142-146 | Hardware, 3.2 GB for the model with an 8,192 context, Ollama 0.23.0 | The Ollama version is in `revision_execution_log.md`. The GPU memory figure is not in FINAL_NUMBERS. |
| 296 | "About the same loss as on the 48 questions where it was missed" | The numbers are in the table above. The interpretation is not tested. |
| 338-345 | Error categories (16 / 8 / 5 / 4 / 2 / 1) and "coded from the final answers" | See the table above. FINAL_NUMBERS rows 44-45 describe the agent-coded error analysis of 42 questions, which has no second coder. Do not describe either as independently coded. |
| 357-360 | Anecdotes (converse of the proportionality theorem, sector area, exercise list chunks, three of four multi-part) | No source in FINAL_NUMBERS. |
| 363-366 | Perturbed question where a passage used π = 3.14 | No source in FINAL_NUMBERS. |
| 395-396 | 34 answers not fully correct on the changed set, 2 repeated the original answer | Not reproduced. |
| 31-35 and 521-523 | "The gain held at 0.6B and on questions with changed numbers" | Supported by TFL T15 §4 (+38.1) and T16 (+13.4 changed set; +11.9 original). |
| (not in paper) | The oracle claim "Giving the model the question's own source passage did not help" (line 299-300; the abstract's "source passage cost 3.3") | The greedy oracle minus closed is −3.8 [−10.5, +2.4] on all 210 (PX). FINAL_NUMBERS holds only the seed-42 thinking oracle: +1.0 on all 210 (F17) and +7.4 [−1.9, +16.7] on the 54 method-passage questions (F18). Greedy oracle on the 54: −5.6 [−18.5, +7.4] (PX). Because only 54 passages teach the method, the claim holds at most for those 54 (see FINAL_NUMBERS row 47). |
| 8-10 | No human grading claim beyond the blind re-grade | There is none in the data. |
| 36, 481 | Time per answer (9.0 s, 25.2 s), tokens per answer, 62 tokens/s | Measured in T14 §5. Not in FINAL_NUMBERS; add them if the paper cites them. |

## 3. Findings that matter most for the paper

1. **No primary result changes.** All four primary hypotheses (H1–H4) survive Holm on the final labels, and every table cell moves by at most 0.6 points, apart from the perturbed-set originals and the recitation clean-subset rows (up to 1.5 points).
2. **One figure and its text disagree with the new runs.** The budget curve and the sentence on lines 484-486 come from a post-hoc truncation of one run. The separate forced-budget runs show thinking already well above the no-thinking model at 1,024 tokens (84.8 against 71.9). These sentences cannot stay as they are.
3. **Three limitation sentences are out of date.** "We did not test a neutral wording" (370), "we did not rerun with equal limits" (507) and "the budget curve is a truncation analysis" (513). All three have been tested since.
4. **The error-analysis table is on a different footing from FINAL_NUMBERS.** The paper uses 36 questions from one greedy run with its own categories. FINAL_NUMBERS uses 42 (union of two runs), coded by the agent. The 36 questions are a subset of the 42.
5. **The human-grading statement has no evidence behind it** in this package.
6. **Perturbed-set text** ("13.4 on both sets", "7 of 67 on both") is no longer true on the final labels: the original-numbers side has moved (+11.9; −11.9), because the final labels changed a few of the 67 originals.
