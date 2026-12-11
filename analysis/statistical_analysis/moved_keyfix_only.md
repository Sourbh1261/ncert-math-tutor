# Numbers that moved: statistical_analysis_v1_rerun_old_labels.md -> statistical_analysis_v2a_keyfix_only.md

| row | old | new |
|---|---|---|
| H1 thinking (3-seed mean) minus greedy no-thinking (stored run), closed book | +17.9 ; [+12.4, +23.5] ; 0.0001 ; 210 ; 0.0004 * | +18.3 ; [+12.9, +23.7] ; 0.0001 ; 210 ; 0.0004 * |
| H3 RAG-3 minus closed book, thinking (3-seed mean) | -3.5 ; [-6.5, -0.6] ; 0.0265 ; 210 ; 0.0265 * | -3.7 ; [-6.5, -0.8] ; 0.0198 ; 210 ; 0.0198 * |
| H4 retrieval effect (mean of RAG-1/3/5 minus closed), passage-trained No-labels minus Plain SFT, 3 seeds | +7.4 ; [+3.1, +12.1] ; 0.0017 ; 210 ; 0.0051 * | +7.6 ; [+3.2, +12.2] ; 0.0013 ; 210 ; 0.0039 * |
| H1 with the mean of the two greedy runs as baseline | +19.4 ; [+14.0, +24.8] ; 0.0001 ; 210 | +19.7 ; [+14.4, +24.9] ; 0.0001 ; 210 |
| H4 restricted to RAG-3 (No-labels minus Plain SFT) | +5.7 ; [+0.5, +11.3] ; 0.0430 ; 210 | +5.9 ; [+0.6, +11.4] ; 0.0383 ; 210 |
| H4 with 'Ours' (method-grounded) instead of No-labels, RAG-1/3/5 (also in section 3b, exploratory) | +6.8 ; [+2.5, +11.3] ; 0.0029 ; 210 | +6.7 ; [+2.4, +11.3] ; 0.0030 ; 210 |
| H1 p=0.0001 Holm=0.0004 | H2 p=0.0023 Holm=0.0051 ; H3 p=0.0265 Holm=0.0265 ; H4 p=0.0017 Holm=0.0051 | H2 p=0.0023 Holm=0.0046 ; H3 p=0.0198 Holm=0.0198 ; H4 p=0.0013 Holm=0.0039 |
| S2 thinking: neutral-prompt RAG-3 minus standard RAG-3 (seeds 42, 7, 13) | -0.3 ; [-3.0, +2.2] ; 0.9052 ; 210 ; 0.9052 | -0.5 ; [-3.2, +2.1] ; 0.8153 ; 210 ; 0.8153 |
| S5 sampled no thinking (7,168 tokens): neutral RAG-3 minus standard RAG-3 (baseline C, seeds 42, 7, 13) | +4.0 ; [+0.2, +8.1] ; 0.0625 ; 210 ; 0.1875 | +3.8 ; [-0.0, +7.8] ; 0.0732 ; 210 ; 0.2196 |
| thinking: neutral RAG-3 minus closed book (3 seeds) | -3.8 ; [-6.8, -0.8] ; 0.0159 ; 210 | -4.1 ; [-7.0, -1.1] ; 0.0095 ; 210 |
| thinking: standard RAG-3 minus closed book (= H3, for reference) | -3.5 ; [-6.5, -0.6] ; 0.0265 ; 210 | -3.7 ; [-6.5, -0.8] ; 0.0198 ; 210 |
| sampled no thinking (7,168): standard RAG-3 minus closed book (condition C, 3 seeds) | -7.3 ; [-12.2, -2.4] ; 0.0048 ; 210 | -7.1 ; [-12.1, -2.4] ; 0.0054 ; 210 |
| oracle minus closed book | +0.0 ; [-4.8, +4.8] ; 1.0000 ; 210 | +0.5 ; [-4.3, +5.2] ; 1.0000 ; 210 |
| H4 variant (exploratory, not in any Holm family): method-grounded 'Ours' minus Plain SFT retrieval effect, RAG-1/3/5, 3 seeds | +6.8 ; [+2.5, +11.3] ; 0.0029 ; 210 | +6.7 ; [+2.4, +11.3] ; 0.0030 ; 210 |
| one random chunk minus closed book | -2.4 ; [-6.7, +1.4] ; 0.3559 ; 210 | -1.9 ; [-6.2, +1.9] ; 0.4772 ; 210 |
| random 3 chunks minus closed book (seed 42 alone) | -1.4 ; [-5.2, +2.4] ; 0.6328 ; 210 | -1.0 ; [-4.8, +2.9] ; 0.8104 ; 210 |
| 1024 | 210 ; 84.3 ; 93 (44%) ; 67.7 (n=93) ; 97.4 (n=117) ; 0 ; 0 | 210 ; 84.8 ; 93 (44%) ; 68.8 (n=93) ; 97.4 (n=117) ; 0 ; 0 |
| forced 2048 minus forced 1024 | +3.3 ; [+0.0, +6.7] ; 0.1146 ; 210 | +2.9 ; [-0.5, +6.2] ; 0.1781 ; 210 |
| closed book | 71.4 ; 68.6 ; 67.1 ; 67.6 ; 70.5 ; 66.7 ; 68.3 (2.0) ; 89.0 ; 88.6 ; 90.5 ; 89.4 (1.0) | 71.4 ; 68.6 ; 67.1 ; 67.6 ; 70.5 ; 66.7 ; 68.3 (2.0) ; 89.0 ; 89.0 ; 91.0 ; 89.7 (1.1) |
| RAG-3 | 61.0 ; 60.5 ; 61.0 ; 61.0 ; 62.4 ; 59.5 ; 61.0 (1.4) ; 91.0 ; 85.7 ; 81.0 ; 85.9 (5.0) | 61.0 ; 60.5 ; 61.0 ; 61.4 ; 62.4 ; 59.5 ; 61.1 (1.5) ; 91.0 ; 85.7 ; 81.4 ; 86.0 (4.8) |
| closed book: D (3-seed mean) minus C (3-seed mean) | +21.1 ; [+16.2, +26.0] ; 0.0001 ; 210 | +21.4 ; [+16.7, +26.3] ; 0.0001 ; 210 |
| RAG-3: C (3-seed mean) minus B (seed 42) | -0.0 ; [-2.9, +2.7] ; 1.0000 ; 210 | +0.2 ; [-2.7, +3.0] ; 1.0000 ; 210 |
| RAG-3: C seed 42 minus B seed 42 (same seed) | +0.0 ; [+0.0, +0.0] ; 1.0000 ; 210 | +0.5 ; [+0.0, +1.4] ; 1.0000 ; 210 |
| C sampled 7,168 (3 seeds pooled): RAG-3 vs closed | 96 ; 50 ; 334 ; 150 ; -46 | 95 ; 50 ; 335 ; 150 ; -45 |
| D thinking (3 seeds pooled): RAG-3 vs closed | 47 ; 25 ; 516 ; 42 ; -22 | 47 ; 24 ; 518 ; 41 ; -23 |
| D thinking: neutral RAG-3 vs closed (3 seeds pooled) | 44 ; 20 ; 519 ; 47 ; -24 | 44 ; 18 ; 521 ; 47 ; -26 |
| D thinking: random 3 chunks vs closed (3 seeds pooled) | 39 ; 21 ; 524 ; 46 ; -18 | 38 ; 20 ; 527 ; 45 ; -18 |
| D thinking: neutral vs standard RAG-3 (baseline = standard) | 36 ; 34 ; 505 ; 55 ; -2 | 36 ; 33 ; 506 ; 55 ; -3 |
| C-type sampled no thinking: neutral vs standard RAG-3 (baseline = standard) | 39 ; 64 ; 345 ; 182 ; +25 | 40 ; 64 ; 345 ; 181 ; +24 |

29 rows differ.