# Numbers that moved: statistical_analysis_v1_rerun_old_labels.md -> statistical_analysis_v2_final_labels.md

| row | old | new |
|---|---|---|
| H1 thinking (3-seed mean) minus greedy no-thinking (stored run), closed book | +17.9 ; [+12.4, +23.5] ; 0.0001 ; 210 ; 0.0004 * | +17.6 ; [+12.2, +23.0] ; 0.0001 ; 210 ; 0.0004 * |
| H2 RAG-3 minus closed book, no thinking, greedy (stored run) | -10.5 ; [-17.1, -4.3] ; 0.0027 ; 210 ; 0.0054 * | -11.0 ; [-17.1, -4.8] ; 0.0011 ; 210 ; 0.0033 * |
| H3 RAG-3 minus closed book, thinking (3-seed mean) | -3.5 ; [-6.5, -0.6] ; 0.0265 ; 210 ; 0.0265 * | -3.7 ; [-6.5, -0.8] ; 0.0198 ; 210 ; 0.0198 * |
| H4 retrieval effect (mean of RAG-1/3/5 minus closed), passage-trained No-labels minus Plain SFT, 3 seeds | +7.4 ; [+3.1, +12.1] ; 0.0017 ; 210 ; 0.0051 * | +7.5 ; [+3.1, +12.2] ; 0.0015 ; 210 ; 0.0033 * |
| H1 with the mean of the two greedy runs as baseline | +19.4 ; [+14.0, +24.8] ; 0.0001 ; 210 | +19.0 ; [+13.9, +24.3] ; 0.0001 ; 210 |
| **H2 with the average of the two greedy runs as baseline (stored run and repeat)** | -9.3 ; [-15.2, -3.6] ; 0.0023 ; 210 | -9.8 ; [-15.7, -4.0] ; 0.0007 ; 210 |
| H2 with the repeat greedy run only | -8.1 ; [-14.8, -1.9] ; 0.0182 ; 210 | -8.6 ; [-15.2, -2.4] ; 0.0115 ; 210 |
| H4 restricted to RAG-3 (No-labels minus Plain SFT) | +5.7 ; [+0.5, +11.3] ; 0.0430 ; 210 | +5.9 ; [+0.6, +11.4] ; 0.0383 ; 210 |
| H4 with 'Ours' (method-grounded) instead of No-labels, RAG-1/3/5 (also in section 3b, exploratory) | +6.8 ; [+2.5, +11.3] ; 0.0029 ; 210 | +7.0 ; [+2.6, +11.5] ; 0.0020 ; 210 |
| H1 p=0.0001 Holm=0.0004 | H2 p=0.0023 Holm=0.0051 ; H3 p=0.0265 Holm=0.0265 ; H4 p=0.0017 Holm=0.0051 | H2 p=0.0007 Holm=0.0021 ; H3 p=0.0198 Holm=0.0198 ; H4 p=0.0015 Holm=0.0030 |
| S2 thinking: neutral-prompt RAG-3 minus standard RAG-3 (seeds 42, 7, 13) | -0.3 ; [-3.0, +2.2] ; 0.9052 ; 210 ; 0.9052 | -0.8 ; [-3.5, +1.9] ; 0.6430 ; 210 ; 0.6430 |
| S3 thinking: random 3 chunks minus closed book (seeds 42, 7, 13) | -2.9 ; [-5.6, -0.3] ; 0.0468 ; 210 ; 0.1872 | -2.7 ; [-5.4, -0.2] ; 0.0581 ; 210 ; 0.2324 |
| S5 sampled no thinking (7,168 tokens): neutral RAG-3 minus standard RAG-3 (baseline C, seeds 42, 7, 13) | +4.0 ; [+0.2, +8.1] ; 0.0625 ; 210 ; 0.1875 | +3.8 ; [-0.0, +7.8] ; 0.0732 ; 210 ; 0.2324 |
| thinking: neutral RAG-3 minus closed book (3 seeds) | -3.8 ; [-6.8, -0.8] ; 0.0159 ; 210 | -4.4 ; [-7.5, -1.4] ; 0.0066 ; 210 |
| thinking: standard RAG-3 minus closed book (= H3, for reference) | -3.5 ; [-6.5, -0.6] ; 0.0265 ; 210 | -3.7 ; [-6.5, -0.8] ; 0.0198 ; 210 |
| sampled no thinking (7,168): standard RAG-3 minus closed book (condition C, 3 seeds) | -7.3 ; [-12.2, -2.4] ; 0.0048 ; 210 | -7.1 ; [-12.1, -2.4] ; 0.0054 ; 210 |
| oracle minus closed book | +0.0 ; [-4.8, +4.8] ; 1.0000 ; 210 | +1.0 ; [-3.3, +5.7] ; 0.8408 ; 210 |
| H4 variant (exploratory, not in any Holm family): method-grounded 'Ours' minus Plain SFT retrieval effect, RAG-1/3/5, 3 seeds | +6.8 ; [+2.5, +11.3] ; 0.0029 ; 210 | +7.0 ; [+2.6, +11.5] ; 0.0020 ; 210 |
| distractor minus closed book (same 84 questions) | -2.4 ; [-9.5, +4.8] ; 0.7549 ; 84 | -1.2 ; [-8.3, +6.0] ; 1.0000 ; 84 |
| one random chunk minus closed book | -2.4 ; [-6.7, +1.4] ; 0.3559 ; 210 | -1.9 ; [-5.7, +1.9] ; 0.4790 ; 210 |
| random 3 chunks minus one random chunk | +1.0 ; [-2.4, +4.3] ; 0.7739 ; 210 | +1.4 ; [-1.9, +4.8] ; 0.5800 ; 210 |
| random 3 chunks minus closed book (seed 42 alone) | -1.4 ; [-5.2, +2.4] ; 0.6328 ; 210 | -0.5 ; [-4.3, +3.3] ; 1.0000 ; 210 |
| greedy: random 3 chunks minus greedy closed book (stored run) | -4.3 ; [-10.0, +1.4] ; 0.1947 ; 210 | -4.8 ; [-10.5, +1.0] ; 0.1434 ; 210 |
| greedy: one random chunk minus greedy closed book (stored run) | -1.9 ; [-7.1, +3.3] ; 0.6039 ; 210 | -2.4 ; [-7.6, +2.9] ; 0.4815 ; 210 |
| greedy: neutral RAG-3 minus greedy closed book (stored run) | -6.7 ; [-12.9, -1.0] ; 0.0384 ; 210 | -7.1 ; [-12.9, -1.4] ; 0.0243 ; 210 |
| 1024 | 210 ; 84.3 ; 93 (44%) ; 67.7 (n=93) ; 97.4 (n=117) ; 0 ; 0 | 210 ; 84.8 ; 93 (44%) ; 68.8 (n=93) ; 97.4 (n=117) ; 0 ; 0 |
| 4096 | 210 ; 88.6 ; 13 (6%) ; 53.8 (n=13) ; 90.9 (n=197) ; 0 ; 0 | 210 ; 88.1 ; 13 (6%) ; 46.2 (n=13) ; 90.9 (n=197) ; 0 ; 0 |
| 7168 (D, unforced; seed 42) | 210 ; 89.0 ; 0 thinking not finished ; n/a ; n/a ; n/a ; n/a | 210 ; 88.6 ; 0 thinking not finished ; n/a ; n/a ; n/a ; n/a |
| forced 2048 minus forced 1024 | +3.3 ; [+0.0, +6.7] ; 0.1146 ; 210 | +2.9 ; [-0.5, +6.2] ; 0.1781 ; 210 |
| forced 4096 minus forced 2048 | +1.0 ; [-1.4, +3.8] ; 0.7353 ; 210 | +0.5 ; [-1.9, +2.9] ; 1.0000 ; 210 |
| closed book | 71.4 ; 68.6 ; 67.1 ; 67.6 ; 70.5 ; 66.7 ; 68.3 (2.0) ; 89.0 ; 88.6 ; 90.5 ; 89.4 (1.0) | 71.9 ; 69.0 ; 67.1 ; 67.6 ; 70.5 ; 66.7 ; 68.3 (2.0) ; 88.6 ; 89.0 ; 91.0 ; 89.5 (1.3) |
| RAG-3 | 61.0 ; 60.5 ; 61.0 ; 61.0 ; 62.4 ; 59.5 ; 61.0 (1.4) ; 91.0 ; 85.7 ; 81.0 ; 85.9 (5.0) | 61.0 ; 60.5 ; 61.0 ; 61.4 ; 62.4 ; 59.5 ; 61.1 (1.5) ; 91.0 ; 85.2 ; 81.4 ; 85.9 (4.8) |
| closed book: D (3-seed mean) minus C (3-seed mean) | +21.1 ; [+16.2, +26.0] ; 0.0001 ; 210 | +21.3 ; [+16.5, +26.2] ; 0.0001 ; 210 |
| closed book: B (seed 42) minus A (stored greedy) | -4.3 ; [-9.5, +0.5] ; 0.1324 ; 210 | -4.8 ; [-10.0, +0.0] ; 0.0966 ; 210 |
| RAG-3: C (3-seed mean) minus B (seed 42) | -0.0 ; [-2.9, +2.7] ; 1.0000 ; 210 | +0.2 ; [-2.7, +3.0] ; 1.0000 ; 210 |
| RAG-3: C seed 42 minus B seed 42 (same seed) | +0.0 ; [+0.0, +0.0] ; 1.0000 ; 210 | +0.5 ; [+0.0, +1.4] ; 1.0000 ; 210 |
| RAG-3: D (3-seed mean) minus C (3-seed mean) | +24.9 ; [+19.8, +29.8] ; 0.0001 ; 210 | +24.8 ; [+19.8, +29.7] ; 0.0001 ; 210 |
| A greedy stored: RAG-3 vs closed | 36 ; 14 ; 114 ; 46 ; -22 | 36 ; 13 ; 115 ; 46 ; -23 |
| A' greedy repeat: RAG-3 vs closed | 32 ; 15 ; 112 ; 51 ; -17 | 32 ; 14 ; 113 ; 51 ; -18 |
| C sampled 7,168 (3 seeds pooled): RAG-3 vs closed | 96 ; 50 ; 334 ; 150 ; -46 | 95 ; 50 ; 335 ; 150 ; -45 |
| D thinking (3 seeds pooled): RAG-3 vs closed | 47 ; 25 ; 516 ; 42 ; -22 | 46 ; 23 ; 518 ; 43 ; -23 |
| D thinking: neutral RAG-3 vs closed (3 seeds pooled) | 44 ; 20 ; 519 ; 47 ; -24 | 46 ; 18 ; 518 ; 48 ; -28 |
| D thinking: random 3 chunks vs closed (3 seeds pooled) | 39 ; 21 ; 524 ; 46 ; -18 | 37 ; 20 ; 527 ; 46 ; -17 |
| D thinking: neutral vs standard RAG-3 (baseline = standard) | 36 ; 34 ; 505 ; 55 ; -2 | 37 ; 32 ; 504 ; 57 ; -5 |
| C-type sampled no thinking: neutral vs standard RAG-3 (baseline = standard) | 39 ; 64 ; 345 ; 182 ; +25 | 40 ; 64 ; 345 ; 181 ; +24 |

45 rows differ.