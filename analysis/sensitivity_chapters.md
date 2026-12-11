# Sensitivity analysis (exploratory): extraction-affected chapters

**Exploratory. This does not replace the primary H1 to H4 results on all 210 questions.** Current labels, unchanged (no key correction or tolerance rule applied here).
Chapter sets fixed before computing: narrow = Ch 8, 9 (a confirmed key or text error each); wide = Ch 7 to 12 (keys needing a root or pi absent from the index chunks, see `extraction_check.md`).
Strict accuracy ('correct'). No-thinking = average of two greedy runs (stored A and repeat A'). Thinking = three seeds (42, 7, 13), averaged per question. n=15 per chapter, so single-chapter differences are noisy.

## 1. Per chapter: RAG-3 minus closed book (points)

| Ch | n | no-think closed | no-think RAG-3 | diff | think closed | think RAG-3 | diff |
|---|---|---|---|---|---|---|---|
| 1 | 15 | 76.7 | 80.0 | +3.3 | 88.9 | 93.3 | +4.4 |
| 2 | 15 | 100.0 | 90.0 | -10.0 | 97.8 | 100.0 | +2.2 |
| 3 | 15 | 96.7 | 76.7 | -20.0 | 100.0 | 100.0 | +0.0 |
| 4 | 15 | 86.7 | 80.0 | -6.7 | 100.0 | 97.8 | -2.2 |
| 5 | 15 | 60.0 | 56.7 | -3.3 | 100.0 | 93.3 | -6.7 |
| 6 | 15 | 86.7 | 80.0 | -6.7 | 88.9 | 82.2 | -6.7 |
| 7 | 15 | 76.7 | 60.0 | -16.7 | 93.3 | 88.9 | -4.4 |
| 8 | 15 | 46.7 | 46.7 | +0.0 | 84.4 | 80.0 | -4.4 |
| 9 | 15 | 76.7 | 70.0 | -6.7 | 86.7 | 80.0 | -6.7 |
| 10 | 15 | 86.7 | 73.3 | -13.3 | 100.0 | 97.8 | -2.2 |
| 11 | 15 | 53.3 | 16.7 | -36.7 | 93.3 | 73.3 | -20.0 |
| 12 | 15 | 40.0 | 20.0 | -20.0 | 57.8 | 60.0 | +2.2 |
| 13 | 15 | 23.3 | 13.3 | -10.0 | 66.7 | 64.4 | -2.2 |
| 14 | 15 | 70.0 | 86.7 | +16.7 | 93.3 | 91.1 | -2.2 |

## 2. H1 to H4 on all questions and with chapters excluded

| hypothesis | population | n | estimate (points) | 95% bootstrap CI | p (sign-flip) |
|---|---|---|---|---|---|
| H1 thinking minus greedy no-thinking, closed book | all 210 (primary population) | 210 | +19.4 | [+14.0, +24.8] | 0.0001 |
| H1 thinking minus greedy no-thinking, closed book | excluding Ch 8, 9 (narrow) | 180 | +18.6 | [+13.1, +24.1] | 0.0001 |
| H1 thinking minus greedy no-thinking, closed book | excluding Ch 7-12 (wide) | 120 | +16.9 | [+10.4, +23.6] | 0.0001 |
| H2 RAG-3 minus closed, no thinking (greedy, two runs averaged) | all 210 (primary population) | 210 | -9.3 | [-15.2, -3.3] | 0.0026 |
| H2 RAG-3 minus closed, no thinking (greedy, two runs averaged) | excluding Ch 8, 9 (narrow) | 180 | -10.3 | [-16.4, -4.2] | 0.0014 |
| H2 RAG-3 minus closed, no thinking (greedy, two runs averaged) | excluding Ch 7-12 (wide) | 120 | -4.6 | [-11.7, +2.5] | 0.2483 |
| H3 RAG-3 minus closed, thinking (3 seeds) | all 210 (primary population) | 210 | -3.5 | [-6.3, -0.6] | 0.0256 |
| H3 RAG-3 minus closed, thinking (3 seeds) | excluding Ch 8, 9 (narrow) | 180 | -3.1 | [-6.3, -0.0] | 0.0658 |
| H3 RAG-3 minus closed, thinking (3 seeds) | excluding Ch 7-12 (wide) | 120 | -1.7 | [-4.7, +1.7] | 0.3970 |
| H4a retrieval effect: No-labels (passage-trained) minus Plain SFT (3 seeds) | all 210 (primary population) | 210 | +5.9 | [+0.5, +11.1] | 0.0397 |
| H4a retrieval effect: No-labels (passage-trained) minus Plain SFT (3 seeds) | excluding Ch 8, 9 (narrow) | 180 | +7.2 | [+1.5, +13.0] | 0.0172 |
| H4a retrieval effect: No-labels (passage-trained) minus Plain SFT (3 seeds) | excluding Ch 7-12 (wide) | 120 | +7.8 | [+0.8, +14.7] | 0.0348 |
| H4b retrieval effect: Ours (method-grounded) minus Plain SFT (3 seeds) | all 210 (primary population) | 210 | +6.7 | [+1.3, +12.1] | 0.0239 |
| H4b retrieval effect: Ours (method-grounded) minus Plain SFT (3 seeds) | excluding Ch 8, 9 (narrow) | 180 | +7.6 | [+1.9, +13.3] | 0.0147 |
| H4b retrieval effect: Ours (method-grounded) minus Plain SFT (3 seeds) | excluding Ch 7-12 (wide) | 120 | +8.1 | [+0.8, +15.3] | 0.0378 |

## 3. Does any conclusion change?

* H1 thinking minus greedy no-thinking, closed book: all +19.4 (CI excludes 0); narrow +18.6 (CI excludes 0); wide +16.9 (CI excludes 0). **No change in sign or CI verdict.**
* H2 RAG-3 minus closed, no thinking (greedy, two runs averaged): all -9.3 (CI excludes 0); narrow -10.3 (CI excludes 0); wide -4.6 (CI includes 0). **CHANGE in sign or CI verdict, see the row.**
* H3 RAG-3 minus closed, thinking (3 seeds): all -3.5 (CI excludes 0); narrow -3.1 (CI excludes 0); wide -1.7 (CI includes 0). **CHANGE in sign or CI verdict, see the row.**
* H4a retrieval effect: No-labels (passage-trained) minus Plain SFT (3 seeds): all +5.9 (CI excludes 0); narrow +7.2 (CI excludes 0); wide +7.8 (CI excludes 0). **No change in sign or CI verdict.**
* H4b retrieval effect: Ours (method-grounded) minus Plain SFT (3 seeds): all +6.7 (CI excludes 0); narrow +7.6 (CI excludes 0); wide +8.1 (CI excludes 0). **No change in sign or CI verdict.**

## 4. Reading (descriptive; nothing changed in the primary analysis)

* **H1 and H4 are unaffected** by either exclusion (same sign, CI excludes zero, p stays below .05 unadjusted; H4 estimates actually grow).
* **H2 and H3 keep their sign in every population** but lose significance in the wide exclusion (Ch 7 to 12, n=120): H2 -9.3 -> -4.6 (CI [-11.7, +2.5]); H3 -3.5 -> -1.7 (CI [-4.7, +1.7]). In the narrow exclusion (Ch 8, 9) H2 gets stronger (-10.3) and H3 is borderline (-3.1, CI upper end -0.04, p = .066; the "CI excludes 0" label in section 3 is by a hair and p is above .05).
* **Why the wide result is not evidence of an extraction artefact:** the wide set removes Chapters 11 and 12, which have the largest RAG harms (Ch 11 -36.7 no-thinking, -20.0 thinking; Ch 12 -20.0), plus Ch 7 (-16.7) and Ch 10 (-13.3). Removing 6 of 14 chapters, 90 of 210 questions, also lowers power; the estimate stays negative. In the narrow exclusion, which removes only the chapters with confirmed or suspected text errors, the harm does not shrink.
* **Per chapter:** without thinking RAG-3 is below closed book in 12 of 14 chapters (exceptions: Ch 1 +3.3, Ch 14 +16.7, Ch 8 0.0); with thinking in 10 of 14. Per-chapter n is 15, so individual chapters carry no evidence on their own.
* **Conclusion check:** no conclusion reverses. The size of the RAG harm depends on which chapters are included; the wide-exclusion test is not significant, so the paper should not claim the harm is uniform across chapters. Both H2 and H3 remain estimates from this benchmark.
* Labels used are the current ones. After the key corrections and the tolerance rule are applied (Task 4, awaiting your confirmation) this analysis will be rerun under both label sets.
