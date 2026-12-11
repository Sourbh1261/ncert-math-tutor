# Numbers that moved: statistical_analysis_v2a_keyfix_only.md -> statistical_analysis_v2_final_labels.md

| row | old | new |
|---|---|---|
| H1 thinking (3-seed mean) minus greedy no-thinking (stored run), closed book | +18.3 ; [+12.9, +23.7] ; 0.0001 ; 210 ; 0.0004 * | +17.6 ; [+12.2, +23.0] ; 0.0001 ; 210 ; 0.0004 * |
| H2 RAG-3 minus closed book, no thinking, greedy (stored run) | -10.5 ; [-17.1, -4.3] ; 0.0027 ; 210 ; 0.0054 * | -11.0 ; [-17.1, -4.8] ; 0.0011 ; 210 ; 0.0033 * |
| H4 retrieval effect (mean of RAG-1/3/5 minus closed), passage-trained No-labels minus Plain SFT, 3 seeds | +7.6 ; [+3.2, +12.2] ; 0.0013 ; 210 ; 0.0039 * | +7.5 ; [+3.1, +12.2] ; 0.0015 ; 210 ; 0.0033 * |
| H1 with the mean of the two greedy runs as baseline | +19.7 ; [+14.4, +24.9] ; 0.0001 ; 210 | +19.0 ; [+13.9, +24.3] ; 0.0001 ; 210 |
| **H2 with the average of the two greedy runs as baseline (stored run and repeat)** | -9.3 ; [-15.2, -3.6] ; 0.0023 ; 210 | -9.8 ; [-15.7, -4.0] ; 0.0007 ; 210 |
| H2 with the repeat greedy run only | -8.1 ; [-14.8, -1.9] ; 0.0182 ; 210 | -8.6 ; [-15.2, -2.4] ; 0.0115 ; 210 |
| H4 with 'Ours' (method-grounded) instead of No-labels, RAG-1/3/5 (also in section 3b, exploratory) | +6.7 ; [+2.4, +11.3] ; 0.0030 ; 210 | +7.0 ; [+2.6, +11.5] ; 0.0020 ; 210 |
| H1 p=0.0001 Holm=0.0004 | H2 p=0.0023 Holm=0.0046 ; H3 p=0.0198 Holm=0.0198 ; H4 p=0.0013 Holm=0.0039 | H2 p=0.0007 Holm=0.0021 ; H3 p=0.0198 Holm=0.0198 ; H4 p=0.0015 Holm=0.0030 |
| S2 thinking: neutral-prompt RAG-3 minus standard RAG-3 (seeds 42, 7, 13) | -0.5 ; [-3.2, +2.1] ; 0.8153 ; 210 ; 0.8153 | -0.8 ; [-3.5, +1.9] ; 0.6430 ; 210 ; 0.6430 |
| S3 thinking: random 3 chunks minus closed book (seeds 42, 7, 13) | -2.9 ; [-5.6, -0.3] ; 0.0468 ; 210 ; 0.1872 | -2.7 ; [-5.4, -0.2] ; 0.0581 ; 210 ; 0.2324 |
| S5 sampled no thinking (7,168 tokens): neutral RAG-3 minus standard RAG-3 (baseline C, seeds 42, 7, 13) | +3.8 ; [-0.0, +7.8] ; 0.0732 ; 210 ; 0.2196 | +3.8 ; [-0.0, +7.8] ; 0.0732 ; 210 ; 0.2324 |
| thinking: neutral RAG-3 minus closed book (3 seeds) | -4.1 ; [-7.0, -1.1] ; 0.0095 ; 210 | -4.4 ; [-7.5, -1.4] ; 0.0066 ; 210 |
| oracle minus closed book | +0.5 ; [-4.3, +5.2] ; 1.0000 ; 210 | +1.0 ; [-3.3, +5.7] ; 0.8408 ; 210 |
| H4 variant (exploratory, not in any Holm family): method-grounded 'Ours' minus Plain SFT retrieval effect, RAG-1/3/5, 3 seeds | +6.7 ; [+2.4, +11.3] ; 0.0030 ; 210 | +7.0 ; [+2.6, +11.5] ; 0.0020 ; 210 |
| distractor minus closed book (same 84 questions) | -2.4 ; [-9.5, +4.8] ; 0.7549 ; 84 | -1.2 ; [-8.3, +6.0] ; 1.0000 ; 84 |
| one random chunk minus closed book | -1.9 ; [-6.2, +1.9] ; 0.4772 ; 210 | -1.9 ; [-5.7, +1.9] ; 0.4790 ; 210 |
| random 3 chunks minus one random chunk | +1.0 ; [-2.4, +4.3] ; 0.7739 ; 210 | +1.4 ; [-1.9, +4.8] ; 0.5800 ; 210 |
| random 3 chunks minus closed book (seed 42 alone) | -1.0 ; [-4.8, +2.9] ; 0.8104 ; 210 | -0.5 ; [-4.3, +3.3] ; 1.0000 ; 210 |
| greedy: random 3 chunks minus greedy closed book (stored run) | -4.3 ; [-10.0, +1.4] ; 0.1947 ; 210 | -4.8 ; [-10.5, +1.0] ; 0.1434 ; 210 |
| greedy: one random chunk minus greedy closed book (stored run) | -1.9 ; [-7.1, +3.3] ; 0.6039 ; 210 | -2.4 ; [-7.6, +2.9] ; 0.4815 ; 210 |
| greedy: neutral RAG-3 minus greedy closed book (stored run) | -6.7 ; [-12.9, -1.0] ; 0.0384 ; 210 | -7.1 ; [-12.9, -1.4] ; 0.0243 ; 210 |
| 4096 | 210 ; 88.6 ; 13 (6%) ; 53.8 (n=13) ; 90.9 (n=197) ; 0 ; 0 | 210 ; 88.1 ; 13 (6%) ; 46.2 (n=13) ; 90.9 (n=197) ; 0 ; 0 |
| 7168 (D, unforced; seed 42) | 210 ; 89.0 ; 0 thinking not finished ; n/a ; n/a ; n/a ; n/a | 210 ; 88.6 ; 0 thinking not finished ; n/a ; n/a ; n/a ; n/a |
| forced 4096 minus forced 2048 | +1.0 ; [-1.4, +3.8] ; 0.7353 ; 210 | +0.5 ; [-1.9, +2.9] ; 1.0000 ; 210 |
| closed book | 71.4 ; 68.6 ; 67.1 ; 67.6 ; 70.5 ; 66.7 ; 68.3 (2.0) ; 89.0 ; 89.0 ; 91.0 ; 89.7 (1.1) | 71.9 ; 69.0 ; 67.1 ; 67.6 ; 70.5 ; 66.7 ; 68.3 (2.0) ; 88.6 ; 89.0 ; 91.0 ; 89.5 (1.3) |
| RAG-3 | 61.0 ; 60.5 ; 61.0 ; 61.4 ; 62.4 ; 59.5 ; 61.1 (1.5) ; 91.0 ; 85.7 ; 81.4 ; 86.0 (4.8) | 61.0 ; 60.5 ; 61.0 ; 61.4 ; 62.4 ; 59.5 ; 61.1 (1.5) ; 91.0 ; 85.2 ; 81.4 ; 85.9 (4.8) |
| closed book: D (3-seed mean) minus C (3-seed mean) | +21.4 ; [+16.7, +26.3] ; 0.0001 ; 210 | +21.3 ; [+16.5, +26.2] ; 0.0001 ; 210 |
| closed book: B (seed 42) minus A (stored greedy) | -4.3 ; [-9.5, +0.5] ; 0.1324 ; 210 | -4.8 ; [-10.0, +0.0] ; 0.0966 ; 210 |
| RAG-3: D (3-seed mean) minus C (3-seed mean) | +24.9 ; [+19.8, +29.8] ; 0.0001 ; 210 | +24.8 ; [+19.8, +29.7] ; 0.0001 ; 210 |
| A greedy stored: RAG-3 vs closed | 36 ; 14 ; 114 ; 46 ; -22 | 36 ; 13 ; 115 ; 46 ; -23 |
| A' greedy repeat: RAG-3 vs closed | 32 ; 15 ; 112 ; 51 ; -17 | 32 ; 14 ; 113 ; 51 ; -18 |
| D thinking (3 seeds pooled): RAG-3 vs closed | 47 ; 24 ; 518 ; 41 ; -23 | 46 ; 23 ; 518 ; 43 ; -23 |
| D thinking: neutral RAG-3 vs closed (3 seeds pooled) | 44 ; 18 ; 521 ; 47 ; -26 | 46 ; 18 ; 518 ; 48 ; -28 |
| D thinking: random 3 chunks vs closed (3 seeds pooled) | 38 ; 20 ; 527 ; 45 ; -18 | 37 ; 20 ; 527 ; 46 ; -17 |
| D thinking: neutral vs standard RAG-3 (baseline = standard) | 36 ; 33 ; 506 ; 55 ; -3 | 37 ; 32 ; 504 ; 57 ; -5 |

35 rows differ.