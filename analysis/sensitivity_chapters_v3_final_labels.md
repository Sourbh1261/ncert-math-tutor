# Sensitivity analysis (exploratory): extraction-affected chapters

**Exploratory. This does not replace the primary H1 to H4 results on all 210 questions.** Labels: known_all.json.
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
| 9 | 15 | 76.7 | 70.0 | -6.7 | 91.1 | 82.2 | -8.9 |
| 10 | 15 | 86.7 | 73.3 | -13.3 | 100.0 | 97.8 | -2.2 |
| 11 | 15 | 53.3 | 16.7 | -36.7 | 91.1 | 71.1 | -20.0 |
| 12 | 15 | 40.0 | 20.0 | -20.0 | 57.8 | 60.0 | +2.2 |
| 13 | 15 | 30.0 | 13.3 | -16.7 | 66.7 | 64.4 | -2.2 |
| 14 | 15 | 70.0 | 86.7 | +16.7 | 93.3 | 91.1 | -2.2 |

## 2. H1 to H4 on all questions and with chapters excluded

| hypothesis | population | n | estimate (points) | 95% bootstrap CI | p (sign-flip) |
|---|---|---|---|---|---|
| H1 thinking minus greedy no-thinking, closed book | all 210 (primary population) | 210 | +19.0 | [+13.9, +24.3] | 0.0001 |
| H1 thinking minus greedy no-thinking, closed book | excluding Ch 8, 9 (narrow) | 180 | +17.9 | [+12.6, +23.2] | 0.0001 |
| H1 thinking minus greedy no-thinking, closed book | excluding Ch 7-12 (wide) | 120 | +16.1 | [+9.7, +22.8] | 0.0001 |
| H2 RAG-3 minus closed, no thinking (greedy, two runs averaged) | all 210 (primary population) | 210 | -9.8 | [-15.5, -4.0] | 0.0013 |
| H2 RAG-3 minus closed, no thinking (greedy, two runs averaged) | excluding Ch 8, 9 (narrow) | 180 | -10.8 | [-16.7, -4.7] | 0.0004 |
| H2 RAG-3 minus closed, no thinking (greedy, two runs averaged) | excluding Ch 7-12 (wide) | 120 | -5.4 | [-12.1, +1.2] | 0.1543 |
| H3 RAG-3 minus closed, thinking (3 seeds) | all 210 (primary population) | 210 | -3.7 | [-6.5, -0.8] | 0.0184 |
| H3 RAG-3 minus closed, thinking (3 seeds) | excluding Ch 8, 9 (narrow) | 180 | -3.1 | [-6.3, -0.0] | 0.0658 |
| H3 RAG-3 minus closed, thinking (3 seeds) | excluding Ch 7-12 (wide) | 120 | -1.7 | [-4.7, +1.7] | 0.3970 |
| H4a retrieval effect: No-labels (passage-trained) minus Plain SFT (3 seeds) | all 210 (primary population) | 210 | +5.9 | [+0.5, +11.3] | 0.0406 |
| H4a retrieval effect: No-labels (passage-trained) minus Plain SFT (3 seeds) | excluding Ch 8, 9 (narrow) | 180 | +7.0 | [+1.3, +12.8] | 0.0197 |
| H4a retrieval effect: No-labels (passage-trained) minus Plain SFT (3 seeds) | excluding Ch 7-12 (wide) | 120 | +7.5 | [+0.6, +14.4] | 0.0432 |
| H4b retrieval effect: Ours (method-grounded) minus Plain SFT (3 seeds) | all 210 (primary population) | 210 | +6.7 | [+1.1, +12.2] | 0.0236 |
| H4b retrieval effect: Ours (method-grounded) minus Plain SFT (3 seeds) | excluding Ch 8, 9 (narrow) | 180 | +7.6 | [+1.7, +13.3] | 0.0154 |
| H4b retrieval effect: Ours (method-grounded) minus Plain SFT (3 seeds) | excluding Ch 7-12 (wide) | 120 | +7.8 | [+0.6, +15.0] | 0.0460 |

## 3. Does any conclusion change?

* H1 thinking minus greedy no-thinking, closed book: all +19.0 (CI excludes 0); narrow +17.9 (CI excludes 0); wide +16.1 (CI excludes 0). **No change in sign or CI verdict.**
* H2 RAG-3 minus closed, no thinking (greedy, two runs averaged): all -9.8 (CI excludes 0); narrow -10.8 (CI excludes 0); wide -5.4 (CI includes 0). **CHANGE in sign or CI verdict, see the row.**
* H3 RAG-3 minus closed, thinking (3 seeds): all -3.7 (CI excludes 0); narrow -3.1 (CI excludes 0); wide -1.7 (CI includes 0). **CHANGE in sign or CI verdict, see the row.**
* H4a retrieval effect: No-labels (passage-trained) minus Plain SFT (3 seeds): all +5.9 (CI excludes 0); narrow +7.0 (CI excludes 0); wide +7.5 (CI excludes 0). **No change in sign or CI verdict.**
* H4b retrieval effect: Ours (method-grounded) minus Plain SFT (3 seeds): all +6.7 (CI excludes 0); narrow +7.6 (CI excludes 0); wide +7.8 (CI excludes 0). **No change in sign or CI verdict.**