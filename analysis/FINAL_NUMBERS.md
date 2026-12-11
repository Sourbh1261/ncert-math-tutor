# FINAL_NUMBERS.md (2026-11-30)

Every number below is on the **final labels**: `known_all.json` (benchmark keys CH9_Q009 and CH8_Q013 corrected; tolerance rule v3 = non-integer decimal keys only; clean-index answers graded). All grading is AI-assisted (answer text only, `grade_new.py` rules). Strict accuracy = 'correct'; unit = question; seeds averaged per question; sign-flip permutation 10,000, bootstrap 5,000, fresh `Random(12345)` per test; differences in percentage points. No paper text is drafted here.

Main command (run from `ncert_pilot/`, env `rag`):
`python run_phase4_analysis.py --labels known_all.json --out statistical_analysis_v3_final_labels.md`  → file **A3** = `statistical_analysis_v3_final_labels.md` (section number in the "where" column).
Clean-index command: `python compare_clean_index.py known_all.json clean_index_comparison_v3.md` → file **CI** = `clean_index_comparison_v3.md`.

| # | quantity | value (estimate [95% CI], p) | file / section | command |
|---|---|---|---|---|
| **Primary family (Holm over 4)** | | | | |
| 1 | H1 thinking (3-seed mean) minus greedy no-think (stored run), closed book | +17.6 [+12.2, +23.0], p .0001, Holm .0004 | A3 §1 | main |
| 2 | H2 RAG-3 minus closed, no thinking, greedy stored run | −11.0 [−17.1, −4.8], p .0011, Holm .0033 | A3 §1 | main |
| 3 | H2 variant, mean of two greedy runs as baseline (Holm .0021 in that family) | −9.8 [−15.7, −4.0], p .0007; repeat run only −8.6 [−15.2, −2.4], p .0115 | A3 §1 variants | main |
| 4 | H3 RAG-3 minus closed, thinking (3 seeds) | −3.7 [−6.5, −0.8], p .0198, Holm .0198 | A3 §1 | main |
| 5 | H4 No-labels minus Plain SFT retrieval effect (mean RAG-1/3/5, 3 seeds) | +7.5 [+3.1, +12.2], p .0015, Holm .0033 | A3 §1 | main |
| 6 | H4 restricted to RAG-3 | +5.9 [+0.6, +11.4], p .0383 | A3 §1 variants | main |
| 7 | H1 with mean of two greedy runs as baseline | +19.0 [+13.9, +24.3], p .0001 | A3 §1 variants | main |
| **Secondary family (Holm over 4)** | | | | |
| 8 | S2 thinking: neutral RAG-3 minus standard RAG-3 | −0.8 [−3.5, +1.9], p .643, Holm .643 | A3 §2 | main |
| 9 | S3 thinking: random 3 chunks minus closed | −2.7 [−5.4, −0.2], p .0581, Holm .2324 | A3 §2 | main |
| 10 | S4 sampled no-think 7,168: random 3 chunks minus closed | −2.5 [−6.5, +1.4], p .2362, Holm .4724 | A3 §2 | main |
| 11 | S5 sampled no-think 7,168: neutral RAG-3 minus standard RAG-3 | +3.8 [−0.0, +7.8], p .0732, Holm .2324 | A3 §2 | main |
| 12 | Outcome rules 1 and 2 (stated, not decided by the script) | Rule 1: S2 CI includes 0, S5 CI includes 0 (lower limit −0.0). Rule 2: S3 CI excludes 0, S4 CI includes 0 | A3 §7 | main |
| **Exploratory (unadjusted)** | | | | |
| 13 | Thinking: neutral RAG-3 minus closed (3 seeds) | −4.4 [−7.5, −1.4], p .0066 | A3 §3a | main |
| 14 | Sampled no-think: neutral RAG-3 minus closed (3 seeds) | −3.3 [−7.9, +1.4], p .1826 | A3 §3a | main |
| 15 | Sampled no-think: standard RAG-3 minus closed (condition C, 3 seeds) | −7.1 [−12.1, −2.4], p .0054 | A3 §3a | main |
| 16 | Method-grounded "Ours" minus Plain SFT (exploratory only, not in any Holm family) | +6.9 [+2.6, +11.4], p .0023 | A3 §1 variants, §3b | main |
| 17 | Seed 42 oracle minus closed, all 210 | +1.0 [−3.3, +5.7], p .84 | A3 §3b | main |
| 18 | **Oracle 54-subset** (method-passage questions, `gold_evidence_kind` = method_passage, V7), seed 42 thinking, oracle minus closed on the same 54 | +7.4 [−1.9, +16.7], p .2194, n = 54 | A3 §3b | main |
| 19 | Distractor minus closed (84 questions) | −1.2 [−8.3, +6.0], p 1.0 | A3 §3b | main |
| 20 | Oracle + distractor minus closed (84 questions) | +2.4 [−3.6, +9.5], p .728 | A3 §3b | main |
| 21 | One random chunk minus closed / random 3 minus one random / random 3 minus closed (seed 42) | −1.9 [−5.7, +1.9], p .479 / +1.4 [−1.9, +4.8], p .58 / −0.5 [−4.3, +3.3], p 1.0 | A3 §3b | main |
| 22 | Greedy (seed-42 context rows are greedy): random 3 / one random / neutral RAG-3 minus greedy closed; neutral minus standard | −4.8 (p .143) / −2.4 (p .482) / −7.1 [−12.9, −1.4], p .0243 / +3.8 [−1.0, +8.6], p .167 | A3 §3c | main |
| **Three-seed means by condition (closed book / RAG-3)** | | | | |
| 23 | A greedy stored | 71.9 / 61.0 | A3 §5 | main |
| 24 | A′ greedy repeat | 69.0 / 60.5 | A3 §5 | main |
| 25 | B sampled no-think 1,024, seed 42 (single seed) | 67.1 / 61.0 | A3 §5 | main |
| 26 | C sampled no-think 7,168, seeds 42 / 7 / 13; mean (SD) | closed 67.6 / 70.5 / 66.7, 68.3 (2.0); RAG-3 61.4 / 62.4 / 59.5, 61.1 (1.5) | A3 §5 | main |
| 27 | D thinking 7,168, seeds 42 / 7 / 13; mean (SD) | closed 88.6 / 89.0 / 91.0, 89.5 (1.3); RAG-3 91.0 / 85.2 / 81.4, 85.9 (4.8) | A3 §5 | main |
| 28 | Paired: D minus C closed; D minus C RAG-3 | +21.3 [+16.5, +26.2]; +24.8 [+19.8, +29.7] (both p .0001) | A3 §5 | main |
| 29 | Paired: C minus B closed (3-seed mean vs seed 42); RAG-3 | +1.1 [−2.2, +4.6], p .58; +0.2 [−2.7, +3.0], p 1.0 (B and C share seed 42, so seed-42 differences are near zero by construction) | A3 §5, §6 | main |
| 30 | Transitions (correct→wrong / wrong→correct): A 36/13, A′ 32/14, B 33/20, C 95/50, D 46/23 | counts of question-runs, RAG-3 vs closed | A3 §5 | main |
| 31 | Unfinished or degenerate rows (thinking unfinished): D closed 2/630, D RAG-3 12/630, neutral 15/630, random-3 7/630; 1 `ctx_overflow` row (CH8_Q011, seed 13) | counts | A3 §5, §6 | main |
| **Forcing curve (closed book, thinking, seed 42, separate sampled runs)** | | | | |
| 32 | Budget 1,024 / 2,048 / 4,096 / 7,168 (D, unforced) | accuracy 84.8 / 87.6 / 88.1 / 88.6 | A3 §4 | main |
| 33 | Forced answers (n, % of 210) | 93 (44%) / 50 (24%) / 13 (6%) / 0 | A3 §4 | main |
| 34 | Accuracy forced vs unforced | 1,024: 68.8 (n 93) vs 97.4 (n 117); 2,048: 58.0 (n 50) vs 96.9 (n 160); 4,096: 46.2 (n 13) vs 90.9 (n 197) | A3 §4 | main |
| 35 | Neighbour differences | 2,048−1,024 +2.9 [−0.5, +6.2], p .178; 4,096−2,048 +0.5 [−1.9, +2.9]; 7,168−4,096 +0.5 [−3.3, +4.3] | A3 §4 | main |
| **Clean-index check (RAG-3, no thinking, sampled 7,168, seeds 42/7/13; exploratory)** | | | | |
| 36 | Closed book / RAG-3 old index / RAG-3 clean index (all 210) | 68.3 / 61.1 / 60.8 | CI table, row "all" | clean-index |
| 37 | RAG-3 minus closed: old index; clean index; clean minus old | −7.1 [−12.1, −2.4], p .0054; −7.5 [−12.1, −2.9], p .0020; −0.3 [−3.7, +3.2], p .925 | CI paired tests | clean-index |
| 38 | Chapters 7–12 (n 90): old minus closed; clean minus closed; clean minus old | −10.4; −11.1 [−18.5, −3.7], p .0036; −0.7 [−5.9, +4.8], p .895 | CI | clean-index |
| 39 | Chapters 1–6, 13, 14 (n 120): old / clean minus closed | −4.7 / −4.7 | CI | clean-index |
| 40 | Per-chapter RAG-3 minus closed (old → clean), Ch 1..14 | −4.4→−11.1, −4.4→−2.2, 0.0→+2.2, −11.1→−8.9, −8.9→−4.4, −4.4→−4.4, −15.6→−8.9, +4.4→−4.4, −4.4→−6.7, −6.7→−11.1, −24.4→−24.4, −15.6→−11.1, −6.7→−4.4, +2.2→−4.4 (n = 15 each; noisy) | CI per-chapter table | clean-index |
| 41 | Retrieval: gold chunk in top 3 (seed 42) old 157 / clean 158 of 210 (different gold-matching on 727 vs 721 chunks); identical retrieved text in both indexes 14/210; root sign or π in retrieved text 87/210 (old 0/210) | counts | CI Retrieval | clean-index |
| 42 | Index build: old 727 chunks (no √, π as "p"); clean 721 chunks, √ in 103, π in 34, ∠ in 86; one chunk embedded from 108 of 120 words | counts | `clean_index_report.md` | `python build_index_clean.py` (see log) |
| 43 | Clean-index run: 630 rows, 0 errors, 1 h 26 min (01:08:36 to 02:34:46) | | `part4_times.txt`, `rev_log_clean_index.txt` | |
| **Error analysis (greedy run, RAG-3 wrong where closed book right; 42 questions; coded by the AI agent, no second coder yet)** | | | | |
| 44 | **Rule:** a question is in the set if, in at least one of the two greedy no-thinking runs (A stored, A2 repeat; `qwen3-ncert-base`), the closed-book answer is correct and the RAG-3 answer is not. On the final labels the set is the same 42 questions (0 added, 0 removed, `broken_in` unchanged). Categories (coded by the AI agent, **no second coder yet**): wrong value after worked solution 18 (E1); final line only part of answer 6 (E3); reversed verdict 6 (E4); wrong formula or method 4 (E5); content copied from passage 3 (E11); other 5 (one each: no working, expression only, gives up, unknown, grading-fragile) | `error_analysis.csv` (coded), `error_analysis_v3.csv` (same 42, final-label check, column `status_v3`) | `python error_analysis_v3_build.py` (original builder `error_analysis_build.py`) |
| 45 | Broken in both greedy runs / run A only / repeat only: 26 / 10 / 6; gold chunk in top 3: 34 of 42 (81%) | same | same |
| **Benchmark and label disclosure** | | | | |
| 46 | Benchmark | 210 questions, 15 per chapter, 14 chapters; 84 with same-chapter distractor (41 different method, 37 related but insufficient, 6 other); run on `benchmark_ch1_14_210q_experiment_FINAL_V5.csv` | `benchmark/benchmark_audit_report_V6.md` | |
| 47 | Oracle passage content (V7 audit): 54 of 210 gold passages teach the method; 124 restate the question; 32 are the exercise list | | `benchmark/benchmark_verification_report_V7.md` | |
| 48 | Key corrections (V5 experiment file only; V6/V7/84q files untouched; backup `backups_2026-11-30/benchmark_ch1_14_210q_experiment_FINAL_V5_BEFORE_keyfix.csv`): CH9_Q009 → `50/3 m`; CH8_Q013 → A = 45°, B ≈ 26.57°. Relabelled 11 answers | `key_relabel_log.csv`, `key_audit.md` | `python apply_keyfix_labels.py` |
| 49 | PDF extraction defects: √ is a vector drawing and was missing from all 727 old chunks, π came out as "p"; CH8_Q013 printed book is tan(A+B)=√3, tan(A−B)=1/√3, A=45°, B=15° (the text the model saw says tan = 3 and 1/3); CH8_Q009 question text dropped a √ (tan A = 1/3 for 1/√3), key unchanged (1 and 0) | | `extraction_check.md`, `ch8_12_key_spotcheck.md` (34 items; printed-book check by the author still pending) | |
| 50 | Tolerance rule (final, v3): number matches key if within max(0.1% of key, half unit of last decimal), applied only to keys whose numbers are all non-integer decimals; integers and fractions exact. Net: 6 labels to correct, 5 to incorrect | `tolerance_relabel_log_v3.csv` | `python apply_tolerance_rule_v3.py` |
| 51 | Reverted from the earlier (all-numbers) rule: CH1_Q010 `lcm = 11349` (2 entries: 68, 70) and CH1_Q012 `22354` (5520), `22340` (7591); back to incorrect. No other exact-integer entry was changed by the rule. | `moved_v2_to_v3.md`, `backups_2026-11-30/known_all_BEFORE_v3_integer_restriction.json` | |
| 52 | Grading: AI-assisted (Claude), final-answer text only; no human grader and no inter-rater agreement computed; every new-answer decision with reason in `grading_judgement_calls_*.txt` (frc, bud713, ctx713, ctxs; clean-index calls in `label_clean.py`); 143 multi-number correct labels outside the rule listed but not changed in `tolerance_listC_review_not_changed.csv` | | | |
| 53 | Sampling and settings: temp 0.6, top_p 0.95, top_k 20, min_p 0; Qwen3-1.7B via Ollama (port 11435); greedy rows are not seeds | | `revision_execution_log.md` | |

**Items only the author can supply (not in any file):** how the 210 questions were selected and whether that was fixed before evaluation; laptop CPU/RAM/OS/driver/CUDA; exact Hugging Face model ID and revision; second coder for `error_analysis.csv`; printed-book check of the 34 CH8–CH12 keys; `paper_final_ieee.tex` (not supplied, so nothing was compared against its text).

**Sensitivity analysis (final labels, exploratory):** `sensitivity_chapters_v3_final_labels.md`, command `python sensitivity_chapters.py --labels known_all.json --out sensitivity_chapters_v3_final_labels.md`. With Chapters 7-12 excluded (n = 120): H2 (two greedy runs averaged) -5.4 [-12.1, +1.2], p .154; H3 -1.7 [-4.7, +1.7], p .397 (both lose significance; sign unchanged). With Chapters 8, 9 excluded (n = 180): H2 -10.8 [-16.7, -4.7], H3 -3.1 [-6.3, -0.0], p .066. All 210: H2 -9.8, H3 -3.7. Note: this script's H4 rows use RAG-3 only (+5.9 No-labels, +6.7 Ours), not the RAG-1/3/5 mean of the primary H4.

**Stale file warning:** `sensitivity_chapters.md`, `MORNING_REPORT.md`, `statistical_analysis_v1_*`, `v2a`, `v2_final_labels` and `clean_index_comparison.md` were produced on earlier label sets and are superseded by the v3 files named above; do not cite them.
