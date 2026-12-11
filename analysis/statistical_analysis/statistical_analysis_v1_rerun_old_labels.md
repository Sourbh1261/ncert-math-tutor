# Statistical analysis (Phase 4): statistical_analysis_v1_rerun_old_labels.md

Generated 2026-11-30 00:29. Label source: `backups_2026-11-30/known_all_BEFORE_keyfix.json`. Script: `run_phase4_analysis.py` (plan fixed in advance; nothing was chosen after seeing data).
Strict accuracy (correct = 1; partial and incorrect = 0). Unit = question; seeds averaged per question first; paired sign-flip permutation test (10,000), bootstrap 95% CI over questions (5,000), a fresh `Random(12345)` for every test. Differences are in percentage points.
Rows whose label was not found in the label source (fell back to the stored annotation): none.

## 1. Primary family: H1 to H4 (Holm over 4)

| hypothesis | estimate | 95% CI | p | n | Holm p |
|---|---|---|---|---|---|
| H1 thinking (3-seed mean) minus greedy no-thinking (stored run), closed book | +17.9 | [+12.4, +23.5] | 0.0001 | 210 | 0.0004 * |
| H2 RAG-3 minus closed book, no thinking, greedy (stored run) | -10.5 | [-17.1, -4.3] | 0.0027 | 210 | 0.0054 * |
| H3 RAG-3 minus closed book, thinking (3-seed mean) | -3.5 | [-6.5, -0.6] | 0.0265 | 210 | 0.0265 * |
| H4 retrieval effect (mean of RAG-1/3/5 minus closed), passage-trained No-labels minus Plain SFT, 3 seeds | +7.4 | [+3.1, +12.1] | 0.0017 | 210 | 0.0051 * |

Variants (not in the Holm family, same data):

| variant | estimate | 95% CI | p | n |
|---|---|---|---|---|
| H1 with the mean of the two greedy runs as baseline | +19.4 | [+14.0, +24.8] | 0.0001 | 210 |
| **H2 with the average of the two greedy runs as baseline (stored run and repeat)** | -9.3 | [-15.2, -3.6] | 0.0023 | 210 |
| H2 with the repeat greedy run only | -8.1 | [-14.8, -1.9] | 0.0182 | 210 |
| H4 restricted to RAG-3 (No-labels minus Plain SFT) | +5.7 | [+0.5, +11.3] | 0.0430 | 210 |
| H4 with 'Ours' (method-grounded) instead of No-labels, RAG-1/3/5 (also in section 3b, exploratory) | +6.8 | [+2.5, +11.3] | 0.0029 | 210 |

H4 uses the paper's definition (`paper_analyses.py`, analysis C). The brief says 'Passage SFT'; both the No-labels and the method-grounded readings are shown, the primary row uses No-labels (passages in training, no labels). The user can pick the other.

Holm for the version of the family that uses the two-run H2:

| H1 p=0.0001 Holm=0.0004 | H2 p=0.0023 Holm=0.0051 | H3 p=0.0265 Holm=0.0265 | H4 p=0.0017 Holm=0.0051 |

## 2. Secondary family: S2 to S5 (Holm over 4)

| test | estimate | 95% CI | p | n | Holm p (over 4) |
|---|---|---|---|---|---|
| S2 thinking: neutral-prompt RAG-3 minus standard RAG-3 (seeds 42, 7, 13) | -0.3 | [-3.0, +2.2] | 0.9052 | 210 | 0.9052 |
| S3 thinking: random 3 chunks minus closed book (seeds 42, 7, 13) | -2.9 | [-5.6, -0.3] | 0.0468 | 210 | 0.1872 |
| S4 sampled no thinking (7,168 tokens): random 3 chunks minus closed book (baseline C, seeds 42, 7, 13) | -2.5 | [-6.5, +1.4] | 0.2362 | 210 | 0.4724 |
| S5 sampled no thinking (7,168 tokens): neutral RAG-3 minus standard RAG-3 (baseline C, seeds 42, 7, 13) | +4.0 | [+0.2, +8.1] | 0.0625 | 210 | 0.1875 |

## 3. Exploratory (no Holm, unadjusted)

### 3a. Three seeds

| comparison | estimate | 95% CI | p | n |
|---|---|---|---|---|
| thinking: neutral RAG-3 minus closed book (3 seeds) | -3.8 | [-6.8, -0.8] | 0.0159 | 210 |
| sampled no thinking (7,168): neutral RAG-3 minus closed book (3 seeds) | -3.3 | [-7.9, +1.4] | 0.1826 | 210 |
| thinking: standard RAG-3 minus closed book (= H3, for reference) | -3.5 | [-6.5, -0.6] | 0.0265 | 210 |
| sampled no thinking (7,168): standard RAG-3 minus closed book (condition C, 3 seeds) | -7.3 | [-12.2, -2.4] | 0.0048 | 210 |

### 3b. Seed 42 only (thinking)

| comparison | estimate | 95% CI | p | n |
|---|---|---|---|---|
| oracle minus closed book | +0.0 | [-4.8, +4.8] | 1.0000 | 210 |
| oracle minus closed book, method-passage questions only (n=54; gold_evidence_kind from V7) | +7.4 | [-1.9, +16.7] | 0.2194 | 54 |
| H4 variant (exploratory, not in any Holm family): method-grounded 'Ours' minus Plain SFT retrieval effect, RAG-1/3/5, 3 seeds | +6.8 | [+2.5, +11.3] | 0.0029 | 210 |
| distractor minus closed book (same 84 questions) | -2.4 | [-9.5, +4.8] | 0.7549 | 84 |
| oracle + distractor minus closed book (same 84 questions) | +2.4 | [-3.6, +9.5] | 0.7280 | 84 |
| one random chunk minus closed book | -2.4 | [-6.7, +1.4] | 0.3559 | 210 |
| random 3 chunks minus one random chunk | +1.0 | [-2.4, +4.3] | 0.7739 | 210 |
| random 3 chunks minus closed book (seed 42 alone) | -1.4 | [-5.2, +2.4] | 0.6328 | 210 |

### 3c. Seed-42 no-thinking context rows are GREEDY (not sampled); baselines are the greedy closed book / RAG-3

| comparison (greedy) | estimate | 95% CI | p | n |
|---|---|---|---|---|
| greedy: random 3 chunks minus greedy closed book (stored run) | -4.3 | [-10.0, +1.4] | 0.1947 | 210 |
| greedy: one random chunk minus greedy closed book (stored run) | -1.9 | [-7.1, +3.3] | 0.6039 | 210 |
| greedy: neutral RAG-3 minus greedy closed book (stored run) | -6.7 | [-12.9, -1.0] | 0.0384 | 210 |
| greedy: neutral RAG-3 minus standard RAG-3 (stored run) | +3.8 | [-1.0, +8.6] | 0.1673 | 210 |

The no-thinking rows for seeds 7 and 13 in `eval_rev_context_s7_13.csv` are **greedy repeats, not seeds**; they are excluded from S4 and S5. Their agreement with seed 42 (a noise-floor check):

| cell | seed 42 | seed-7 repeat | seed-13 repeat |
|---|---|---|---|
| greedy random3 | 67.1 | 68.1 | 68.1 |
| greedy neutral | 64.8 | 64.8 | 64.8 |

## 4. Forced answer budgets (closed book, thinking model, seed 42, num_ctx 10240)

**Each budget is a separate sampled run, not a truncation of one longer run.** The 7,168 point is the existing unforced run D (seed 42). Forced = the thinking cap was reached and `</think>` was inserted.

| budget | n | accuracy | forced | accuracy, forced | accuracy, unforced | ctx_overflow rows | errors |
|---|---|---|---|---|---|---|---|
| 1024 | 210 | 84.3 | 93 (44%) | 67.7 (n=93) | 97.4 (n=117) | 0 | 0 |
| 2048 | 210 | 87.6 | 50 (24%) | 58.0 (n=50) | 96.9 (n=160) | 0 | 0 |
| 4096 | 210 | 88.6 | 13 (6%) | 53.8 (n=13) | 90.9 (n=197) | 0 | 0 |
| 7168 (D, unforced; seed 42) | 210 | 89.0 | 0 thinking not finished | n/a | n/a | n/a | n/a |

Accuracy by budget with the Wilson interval is in the table above only as point values; differences between neighbouring budgets (seed 42, same questions, separate sampled runs, exploratory):

| comparison | estimate | 95% CI | p | n |
|---|---|---|---|---|
| forced 2048 minus forced 1024 | +3.3 | [+0.0, +6.7] | 0.1146 | 210 |
| forced 4096 minus forced 2048 | +1.0 | [-1.4, +3.8] | 0.7353 | 210 |
| unforced 7168 (D, seed 42) minus forced 4096 | +0.5 | [-3.3, +4.3] | 1.0000 | 210 |

## 5. Four-way table: A greedy (two runs), B sampled 1,024 (seed 42), C sampled 7,168 (3 seeds), D thinking 7,168 (3 seeds)

| condition | A greedy, stored | A' greedy, repeat | B sampled 1,024, s42 | C seed 42 | C seed 7 | C seed 13 | C mean (SD) | D seed 42 | D seed 7 | D seed 13 | D mean (SD) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| closed book | 71.4 | 68.6 | 67.1 | 67.6 | 70.5 | 66.7 | 68.3 (2.0) | 89.0 | 88.6 | 90.5 | 89.4 (1.0) |
| RAG-3 | 61.0 | 60.5 | 61.0 | 61.0 | 62.4 | 59.5 | 61.0 (1.4) | 91.0 | 85.7 | 81.0 | 85.9 (5.0) |

Paired differences (exploratory, same questions):

| difference | estimate | 95% CI | p | n |
|---|---|---|---|---|
| closed book: C (3-seed mean) minus B (seed 42) | +1.1 | [-2.2, +4.6] | 0.5831 | 210 |
| closed book: C seed 42 minus B seed 42 (same seed) | +0.5 | [+0.0, +1.4] | 1.0000 | 210 |
| closed book: D (3-seed mean) minus C (3-seed mean) | +21.1 | [+16.2, +26.0] | 0.0001 | 210 |
| closed book: B (seed 42) minus A (stored greedy) | -4.3 | [-9.5, +0.5] | 0.1324 | 210 |
| RAG-3: C (3-seed mean) minus B (seed 42) | -0.0 | [-2.9, +2.7] | 1.0000 | 210 |
| RAG-3: C seed 42 minus B seed 42 (same seed) | +0.0 | [+0.0, +0.0] | 1.0000 | 210 |
| RAG-3: D (3-seed mean) minus C (3-seed mean) | +24.9 | [+19.8, +29.8] | 0.0001 | 210 |
| RAG-3: B (seed 42) minus A (stored greedy) | +0.0 | [-4.8, +5.2] | 1.0000 | 210 |

### Transition tables, RAG (or other) versus closed book, pooled over the runs listed (counts of question-runs)

| comparison | correct to wrong | wrong to correct | stay correct | stay wrong | net |
|---|---|---|---|---|---|
| A greedy stored: RAG-3 vs closed | 36 | 14 | 114 | 46 | -22 |
| A' greedy repeat: RAG-3 vs closed | 32 | 15 | 112 | 51 | -17 |
| B sampled 1,024 s42: RAG-3 vs closed | 33 | 20 | 108 | 49 | -13 |
| C sampled 7,168 (3 seeds pooled): RAG-3 vs closed | 96 | 50 | 334 | 150 | -46 |
| D thinking (3 seeds pooled): RAG-3 vs closed | 47 | 25 | 516 | 42 | -22 |
| D thinking: neutral RAG-3 vs closed (3 seeds pooled) | 44 | 20 | 519 | 47 | -24 |
| D thinking: random 3 chunks vs closed (3 seeds pooled) | 39 | 21 | 524 | 46 | -18 |
| D thinking: neutral vs standard RAG-3 (baseline = standard) | 36 | 34 | 505 | 55 | -2 |
| C-type sampled no thinking: neutral RAG-3 vs closed (3 seeds pooled) | 79 | 58 | 351 | 142 | -21 |
| C-type sampled no thinking: random 3 chunks vs closed (3 seeds pooled) | 65 | 49 | 365 | 151 | -16 |
| C-type sampled no thinking: neutral vs standard RAG-3 (baseline = standard) | 39 | 64 | 345 | 182 | +25 |

### Unfinished or degenerate answers (rows, pooled over seeds)

A row is counted if it has no `Final answer:` line, if the generation hit its token limit (`done_reason` = length), or if (thinking) the thinking did not finish.

| condition | rows | no final answer | hit token limit | thinking unfinished |
|---|---|---|---|---|
| A greedy stored, closed | 210 | 2 | 0 | n/a |
| A greedy stored, RAG-3 | 210 | 2 | 0 | n/a |
| A' greedy repeat, closed | 210 | 3 | 4 | n/a |
| A' greedy repeat, RAG-3 | 210 | 3 | 2 | n/a |
| B sampled 1,024 s42, closed | 210 | 2 | 3 | n/a |
| B sampled 1,024 s42, RAG-3 | 210 | 2 | 1 | n/a |
| C sampled 7,168, closed | 630 | 3 | 3 | n/a |
| C sampled 7,168, RAG-3 | 630 | 2 | 2 | n/a |
| D thinking, closed | 630 | 2 | 2 | 2 |
| D thinking, RAG-3 | 630 | 12 | 12 | 12 |
| thinking neutral RAG-3 | 630 | 15 | 15 | 15 |
| thinking random 3 chunks | 630 | 7 | 7 | 7 |
| sampled no thinking, neutral RAG-3 (CTX) | 630 | 2 | 3 | n/a |
| sampled no thinking, random 3 chunks (CTX) | 630 | 4 | 1 | n/a |
| forced budget 1024 | 210 | 1 | 1 | 0 |
| forced budget 2048 | 210 | 0 | 0 | 0 |
| forced budget 4096 | 210 | 0 | 0 | 0 |

## 6. Design checks

* Random-chunk consistency: 420 (condition, question) cells, drawn from different seeds and modes; cells with more than one distinct chunk set: **0** (the chunk is the same for every seed and mode).
* Rows flagged `ctx_overflow`: [('C10_MATH_CH8_Q011', 'qwen3-ncert-base-think', 'rag_k3', '13', 'neutral', '1220', '8192', '7168', 'incorrect')]. These are rows where prompt tokens + 7,168 output tokens exceed num_ctx 8192 (prompt 1,220 tokens): the answer was cut at the context limit, the row is also an unfinished-thinking row. It stays in the data (dropping it would be a post-hoc choice) and is counted as a generation failure; effect on any estimate is at most 1 question-run.
* B (sampled, 1,024 tokens, seed 42) and C seed 42 (sampled, 7,168 tokens, seed 42) share the sampling seed, so their answers are identical unless a generation exceeds 1,024 tokens; B-versus-C seed-42 differences are therefore near zero by construction and the C minus B comparison on the 3-seed mean is the informative one.
* `ctx_overflow` = yes in 1 of the rows that carry the column; rows with `[ERROR]` responses: 0.
* Neutral prompt, exact text. Old item 2: "2. Use the supplied textbook context when it is available." New item 2: "2. The textbook passages below were found by an automatic search and may not be relevant. Use them only if they help." Old item 4: "4. If the supplied context is insufficient, say so, then answer as best you can." New item 4: "4. If the passages are not useful, ignore them and solve the question yourself."
* Seed-42 no-thinking context rows and the seed-7/13 no-thinking rows in `eval_rev_context_s7_13.csv` are greedy. They are not used in S4 or S5.

## 7. The pre-written outcome rules (reported only; no interpretation beyond the written rules)

**Rule 1 (neutral prompt):** 'if S2 and S5 show a much smaller harm with the neutral prompt (CI excludes zero), the headline says the harm depends partly on the prompt'.
* S2 (thinking, neutral minus standard): -0.3 [-3.0, +2.2], CI includes zero. Reference harm H3 (standard RAG-3 minus closed): -3.5.
* S5 (sampled no thinking, neutral minus standard): +4.0 [+0.2, +8.1], CI excludes zero. Reference harm (C, standard RAG-3 minus closed): -7.3.
* Whether 'much smaller' is met is the reader's call on these numbers; the script does not decide it.

**Rule 2 (random chunk):** 'if S3 and S4 show a random chunk lowers accuracy as much as the retrieved chunk, the paper says added text rather than retrieval quality is the cause; otherwise keep the wording and add the controls'.
* S3 (thinking, random 3 chunks minus closed): -2.9 [-5.6, -0.3], CI excludes zero. Reference: H3 (RAG-3 minus closed) -3.5.
* S4 (sampled no thinking, random 3 chunks minus closed): -2.5 [-6.5, +1.4], CI includes zero. Reference: C RAG-3 minus closed -7.3.