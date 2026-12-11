# EVIDENCE_FOR_PAPER

Generated 2026-11-30 by `python evidence_for_paper.py` (CPU only). Read-only on results, labels, benchmark and index. No paper text. Anything not logged is marked **NOT LOGGED** and is not estimated.
Latency (`latency_s`) is wall-clock time of the Ollama chat call(s) measured by the run script (`time.time()` around the request; includes the client round trip, about 2 s per request on this machine, and for forced runs both calls). Closed book, so no retrieval time. All runs were on the RTX 3050 laptop; runs happened on different days and the machine was not otherwise controlled, so differences of a few percent between rows are not meaningful.

## 1. Time per answer and tokens per answer, closed book (Qwen3-1.7B, 210 questions per seed)

Source files are raw run files in `ncert_pilot/` (the same rows are in `results_v2/*_annotated.csv`). Command for every row of this table: `python evidence_for_paper.py` (section 1; the means are `statistics.mean` over the column `latency_s` / `output_tokens`).

| Configuration | Seeds | Source file | Rows | Mean latency (s) | Median (s) | Mean output tokens | Notes |
|---|---|---|---|---|---|---|---|
| Forced thinking budget 1024 (closed book, separate sampled run) | 42 | `eval_rev_forcing.csv` | 210 (latency n=210) | 15.18 | 16.1 | 817 (n=210) | num_ctx 10,240; two calls (thinking, then answer); output_tokens = thinking + answer tokens |
| Forced thinking budget 2048 (closed book, separate sampled run) | 42 | `eval_rev_forcing.csv` | 210 (latency n=210) | 26.38 | 15.6 | 1133 (n=210) | num_ctx 10,240; two calls (thinking, then answer); output_tokens = thinking + answer tokens |
| Forced thinking budget 4096 (closed book, separate sampled run) | 42 | `eval_rev_forcing.csv` | 210 (latency n=210) | 23.33 | 15.9 | 1393 (n=210) | num_ctx 10,240; two calls (thinking, then answer); output_tokens = thinking + answer tokens |
| Thinking, unforced, 7,168 cap (D) seed 42 | 42 | `eval_think_recite_seed42.csv` | 210 (latency n=210) | 25.17 | 14.3 | 1560 (n=210) | num_ctx 8,192 |
| Thinking, unforced (D) seed 7 | 7 | `experiments/E6_thinking_rag_recite/eval_think_extra_seed7.csv` | 210 (latency n=210) | 27.06 | 16.3 | 1596 (n=210) | num_ctx 8,192 |
| Thinking, unforced (D) seed 13 | 13 | `experiments/E6_thinking_rag_recite/eval_think_extra_seed13.csv` | 210 (latency n=210) | 25.54 | 15.7 | 1597 (n=210) | num_ctx 8,192 |
| Thinking, unforced (D), seeds 42+7+13 pooled | 42, 7, 13 | `the three files above` | 630 (latency n=630) | 25.92 | 15.4 | 1585 (n=630) | pooled rows |
| No thinking, greedy, stored run (A) | greedy (temperature 0, seed 42) | `experiments/E2_finetune_formats_seed42/eval_v2.csv` | 210 (latency n=210) | 9.04 | 8.5 | **NOT LOGGED** | num_ctx 8,192, 1,024-token cap; output_tokens NOT LOGGED in this file |
| No thinking, greedy, repeat run (A') | greedy (temperature 0, seed 42) | `eval_rev_greedy_repeat.csv` | 210 (latency n=210) | 6.21 | 5.6 | 301 (n=210) | num_ctx 8,192, 1,024-token cap |
| No thinking, sampled, 1,024 cap (B) | 42 | `eval_nothink_temp06_seed42.csv` | 210 (latency n=210) | 6.00 | 5.5 | 291 (n=210) | temperature 0.6, num_ctx 8,192 |
| No thinking, sampled, 7,168 cap (C) seed 42 | 42 | `eval_rev_budget.csv` | 210 (latency n=210) | 6.57 | 5.6 | 325 (n=210) | num_ctx 8,192 |
| No thinking, sampled, 7,168 cap (C) seed 7 | 7 | `eval_rev_budget_s7_13.csv` | 210 (latency n=210) | 6.53 | 5.6 | 324 (n=210) |  |
| No thinking, sampled, 7,168 cap (C) seed 13 | 13 | `eval_rev_budget_s7_13.csv` | 210 (latency n=210) | 6.57 | 5.7 | 327 (n=210) |  |
| No thinking, sampled, 7,168 cap (C), seeds 42+7+13 pooled | 42, 7, 13 | `eval_rev_budget.csv + eval_rev_budget_s7_13.csv` | 630 (latency n=630) | 6.56 | 5.6 | 325 (n=630) | pooled rows |

The unforced thinking runs (D) have no token cap other than 7,168; the forced runs cap only the thinking part (1,024, 2,048 or 4,096) and then ask for the answer in a second call, so their latency includes both calls. Prompt-evaluation time and generation time are not stored separately in any CSV (**NOT LOGGED**; only `prompt_tokens`, `output_tokens` and total `latency_s`).

## 2. Perturbed set (`benchmark/benchmark_perturbed_v1.csv`)

Command: `python evidence_for_paper.py` (section 2). Files: `benchmark/benchmark_perturbed_v1.csv` (column `answer_changed`), `eval_perturbed_seed42_annotated.csv` (graded answers; labels are the stored ones from `grade_perturbed.py`, not re-derived from `known_all.json`).

| Quantity | Value | Source |
|---|---|---|
| Questions | 67 | benchmark_perturbed_v1.csv |
| `answer_changed` = yes / no | 66 / 1 (the one unchanged: C10_MATH_CH4_Q014_P) | column `answer_changed` |
| Questions whose answer is a label (class word, yes/no or MCQ letter) and changed | 7: classification word 3, yes/no 2, MCQ letter 2 | `original_reference_answer` vs `reference_answer` (rule: neither contains a digit, or it is a single option letter A-D or yes/no) |
| Who changes category | CH3_Q004 (Coincident → Parallel); CH3_Q005 (Parallel → Intersect at a point); CH3_Q007 (Inconsistent → Consistent); CH5_Q008 (No → Yes); CH7_Q003 (No → Yes); CH10_Q004 (A → C); CH10_Q005 (B → D) | same |
| "Category change" definition | **NOT LOGGED.** The file has no category-change column and `make_perturbed_benchmark.py` does not define one. Under the rule above the count is 7 (classification words 3, yes/no 2, MCQ letters 2). The paper's "five" matches classification words plus yes/no flips (3 + 2) and leaves out the two MCQ letter changes. State the definition used. | |

Recomputation of "34 answers on the changed set that were not fully correct, only two repeated the original textbook answer":

* Answers on the changed set: 268 (67 questions × 4 conditions: no thinking and thinking, closed book and RAG-3; seed 42).
* Not 'correct' (stored label): **34** = 30 incorrect + 4 partial. So "34" holds, and it counts all four conditions together (no-think closed 11, no-think RAG-3 18, thinking closed 2, thinking RAG-3 3).
* Final answers that repeat the original answer (original key's unique numbers, or the same option letter, or the same ratio, appear in the model's final answer): **2**: CH7_Q012_P (nothink, rag_k3): original `2 : 7.`, new key `1 : 2.`, model `2:7`; CH10_Q005_P (nothink, rag_k3): original `B`, new key `D`, model `B`. I also looked at all 34 final answers (printed next to the original and new keys); no others repeat the original answer. So "2" holds.
* Caveat: both repeats are no-thinking RAG-3 answers; the other 32 wrong answers are other errors (e.g. CH3_Q005_P says the lines are coincident).

## 3. Composition of the 210 questions

Command: `python evidence_for_paper.py` (section 3). Column: `question_origin` (`exercise` = from a chapter exercise, checked against the NCERT Answers/Hints; `summary` = from the chapter text, checked against the chapter PDF). The column `verification_status` agrees with it.

| File | exercise | summary (chapter-text / concept) | Note |
|---|---|---|---|
| `benchmark/benchmark_ch1_14_210q_experiment_FINAL_V5.csv` (the file every run used) | 197 | 13 | |
| `benchmark/benchmark_ch1_14_210q_experiment_FINAL_V7.csv` (release version) | 193 | 17 | the four questions that changed class: C10_MATH_CH2_Q001, C10_MATH_CH2_Q002, C10_MATH_CH2_Q003, C10_MATH_CH2_Q015 (CH2_Q001-Q003, Q015; V7 report: chapter-text questions that had been labelled exercise) |

The paper's 193 / 17 is the V7 count. The runs were made on V5 (197 / 13). For the four relabelled questions the question text is identical in V5 and V7; the key is identical for three and differs only in typography for CH2_Q015 (`alphabeta` vs `alpha*beta`). `question_type` in V7 (a different column): direct_numerical 99, application_word_problem 44, conceptual 16, proof 9, conceptual_check 8, mcq 8, formula_application 5, consistency_classification 4, classification_by_ratios 3, graphical_classification 3, conceptual_application 2, formula 2, conceptual_definition 1, conceptual_geometry 1, conceptual_fact 1, conceptual_formula 1, graphical_solution 1, construct_equation 1, true_false 1. 'Concept question' in the paper = `question_origin` = summary, not `question_type` = conceptual.

Questions where V7 differs from what the runs used (column `release_note` in the V7 file, plus the 2026-11-30 key fixes applied to the V5 file only; backup `backups_2026-11-30/benchmark_ch1_14_210q_experiment_FINAL_V5_BEFORE_keyfix.csv`):

* C10_MATH_CH2_Q011: V7: wording restored to NCERT Exercise 2.2 Q2(iii) (product sqrt(5); key x^2 + sqrt(5)). Evaluation runs used 'product 5' and graded answers against x^2 + 5.
* C10_MATH_CH3_Q001: Evidence page: pdf 7 vs printed 31 does not match the chapter offset of 23; check against the PDF.
* C10_MATH_CH3_Q002: Evidence page: pdf 7 vs printed 31 does not match the chapter offset of 23; check against the PDF.
* C10_MATH_CH7_Q008: Gold chunk is the neighbouring exercise text (Ex 7.1 Q6-Q8); it does not contain this question.
* C10_MATH_CH8_Q009: V7: wording restored to NCERT Exercise 8.1 Q9 (tan A = 1/sqrt(3)). Key unchanged (1; 0). Evaluation runs used 'tan A = 1/3', which has the same answers.
* C10_MATH_CH8_Q013: V6: question restored to NCERT Exercise 8.2 Q3; V7: gold evidence and oracle context now match it. Evaluation runs used tan(A + B) = 3, tan(A - B) = 1/3 in question and oracle; grading accepted A = 45, B = 15 and A = 45, B = 26.57
* C10_MATH_CH9_Q009: V6: answer key corrected from 16*sqrt(3)/3 m to 50/3 m (NCERT: 16 2/3 m). Grading already used 50/3 m.
* CH8_Q013 and CH9_Q009 keys in the V5 file were corrected on 2026-11-30 (`key_relabel_log.csv`); runs graded under the corrected keys (`known_all.json` relabelled).

## 4. Retrieval recall of the gold chunk

Gold chunk = chunk whose text covers at least 60% of the words of `gold_evidence_text` (V5 file, `common.find_gold_chunks`, as in `run_pilot.py` / `run_revision.py`); computed separately for each index, so the 'gold' set differs between the 727-chunk and the 721-chunk index. Query = the question text; embedding = Ollama `all-minilm`; Chroma cosine; top 5 once, sliced to 1 and 3.

Commands: logged values: `python evidence_for_paper.py` (section 4, counts of `gold_in_top_k` in `results_v2/eval_v2_annotated.csv` and `results_v2/eval_rev_clean_index_rag3_annotated.csv`). Recomputed values: `CUDA_VISIBLE_DEVICES=-1 OLLAMA_HOST=127.0.0.1:11435 ollama serve` (CPU only, stopped afterwards) then `python evidence_retrieval.py` -> `evidence_retrieval.json`.

| Index | Basis | n/a (no gold chunk) | Questions with a gold chunk | Hit@1 | Hit@3 | Hit@5 |
|---|---|---|---|---|---|---|
| old (`chroma_db`, 727 chunks) | **logged** in the run files, denominator 210 | 5 | 205 | 125/210 = 59.5% | 157/210 = 74.8% | 177/210 = 84.3% |
| old | logged, denominator = questions with a gold chunk | | 205 | 125/205 = 61.0% | 157/205 = 76.6% | 177/205 = 86.3% |
| old | recomputed on CPU, denominator 205 | 5 | 205 | 125/205 = 61.0% | 156/205 = 76.1% | 177/205 = 86.3% |
| clean (`chroma_db_clean`, 721 chunks) | **logged** top 3 only (seed-42 rows), denominator 210 | 12 | 198 | NOT LOGGED | 158/210 = 75.2% | NOT LOGGED |
| clean | logged top 3, denominator = questions with a gold chunk | | 198 | | 158/198 = 79.8% | |
| clean | recomputed on CPU, denominator 198 | 12 | 198 | 122/198 = 61.6% | 158/198 = 79.8% | 177/198 = 89.4% |
| clean | recomputed, denominator 210 | | | 58.1% | 75.2% | 84.3% |

Reproduction check of the CPU recomputation against the logged GPU runs: old index, top-3 chunk ids identical for 209/210 questions and gold sets for 210/210; clean index, top-3 ids 210/210 and gold sets 210/210; largest difference in a logged similarity score 0.0005. The one old-index top-3 difference is a near-tie (CH3_Q013: ranks 4 and 5 swap; CH13_Q015, CH14_Q012 differ only at ranks 3-5 by 0.0001), so the recomputed old Hit@3 is 156 against the logged 157. **Use the logged numbers for the old index (125 / 157 / 177 of 205 = 61.0% / 76.6% / 86.3%) and say the clean-index Hit@1 and Hit@5 are recomputed (CPU) values.**
The earlier paper line "61%, 77% and 86%" is the old-index logged value on the 205 questions that have a gold chunk; `paper_tests/T6_retrieval_quality.txt` gives 59.5 / 74.8 / 84.3 with denominator 210.

## 5. Training facts

Command: `python evidence_for_paper.py` (section 5). Sources: `exemplar_all_questions.json`, `worked_solutions.json`, `train_*.jsonl`, `adapters*/*/checkpoint-*/trainer_state.json`, `adapters*/*/adapter_model.safetensors` header, `adapters/qwen3_1.7b_plain_sft/adapter_config.json`, `finetune_qlora.py`, `generate_solutions.py`.

| Quantity | Value | Source |
|---|---|---|
| NCERT Exemplar questions in the parsed set | 623 | `exemplar_all_questions.json` |
| Exemplar questions for which a worked solution was attempted | 263 | `worked_solutions.json` |
| Solutions verified against the Exemplar answer | 245 (= number of lines in `train_plain_sft.jsonl`: 245) | `worked_solutions.json` field `verified` |
| of which written with the answer as a hint (`hinted` = True) | 47 (verified without hint 198; failed 18) | `worked_solutions.json`; `generate_solutions.py` marks hinted solutions |
| Training examples per style | Plain SFT 245; RAFT / CoN / Trust-Align / No-labels / Ours 980 each | line counts of `train_*.jsonl` |
| Optimiser steps | Plain SFT 1 epoch: 31; Passage styles (No-labels etc.), 1 epoch: 123; Plain SFT 4-epoch control: 124 | `max_steps` in `trainer_state.json` of the saved checkpoints (seeds 42, 7, 13) |
| Batch / accumulation / max length / learning rate | 1 × 8 = 8; 2,048; 2e-4 (script defaults; the paper runs used `--epochs 1`) | `finetune_qlora.py` argparse defaults (epochs default 3, runs used 1 per README) |
| LoRA | rank 16, alpha 32, dropout 0.05, target modules v_proj, down_proj, gate_proj, k_proj, q_proj, up_proj, o_proj | `adapter_config.json` |
| Trainable (adapter) parameters | 17,432,576 (all BF16) | safetensors header of `adapter_model.safetensors` |
| Adapter size on disk | 34,917,504 bytes = 34.9 MB (33.3 MiB) for every Qwen3 adapter | file sizes |
| Trainable share of all weights ("about 0.9%") | **NOT LOGGED** (no total-parameter count is stored; 17.43 M is 1.0% of a nominal 1.7 B and 0.86% of 2.03 B; state the denominator you use) | |
| GPU memory during training ("1.84 GB after model load") | **NOT LOGGED in a run log.** `finetune_qlora.py` prints it (line 215) but the training stdout was not kept. The number appears only in a note: `handoff/docs/novelty_check_and_research_questions.md` line 71. | |
| Training time per model ("5.0 to 6.7 h") | **NOT LOGGED in a run log**: `trainer_state.json` has no timestamps and no `train_runtime`. Appears only in the same note. | |
| Benchmark/training overlap | `benchmark/leakage_check.csv` (n-gram check, produced when the benchmark was built; not re-run here) | |

## 6. Tokens per second and GPU memory, Qwen3-1.7B (q8_0), num_ctx 8,192

Command: `python evidence_for_paper.py` (section 6). Throughput is **end-to-end** (sum of `output_tokens` ÷ sum of `latency_s`), so it includes prompt evaluation, the HTTP round trip and, for forced runs, two calls. Ollama's own `eval_duration` / `eval_count` timing is **NOT LOGGED** in any CSV.

| Configuration | Source | Rows | Output tokens per second (end-to-end) |
|---|---|---|---|
| Thinking, unforced (D), seeds 42+7+13, closed book | `the three D files` | 630 | 61.1 |
| Thinking, unforced (D), seed 42, RAG-3 | `eval_think_recite_seed42.csv` | 210 | 58.7 |
| No thinking, sampled 7,168 (C), seeds 42+7+13, closed book | `eval_rev_budget.csv + eval_rev_budget_s7_13.csv` | 630 | 49.6 |
| No thinking, greedy repeat (A'), closed book | `eval_rev_greedy_repeat.csv` | 210 | 48.5 |

GPU memory at num_ctx 8,192 (from logs only):

| Item | Value | Source |
|---|---|---|
| `ollama ps` for `qwen3-ncert-base-think` | 3.2 GB, 100% GPU, context 8192 | `experiments/E6_thinking_rag_recite/probe_log2.txt` lines 5-6 |
| Ollama load log for `qwen3-ncert-base` (clean-index run, 2026-11-30 01:08:14) | model weights 1.7 GiB on GPU + 315.3 MiB on CPU (the embedding table), KV cache 896.0 MiB, compute graph 98.0 MiB (GPU) + 4.0 MiB (CPU); total memory 3.0 GiB; all 29 of 29 layers offloaded to the GPU; KvSize 8192, flash attention enabled | `ollama_clean_index.log` lines 892-915 |
| Measured GPU use (nvidia-smi) at num_ctx 8,192 | **NOT LOGGED.** The only nvidia-smi-style reading in the logs is 3,250 of 4,096 MiB at num_ctx **10,240** (forcing smoke test, `ollama ps` 100% GPU) | `revision_execution_log.md`, 2026-11-28 table, row 21:03-21:07 |
| Hardware lines (CPU, RAM, OS build, driver, CUDA version) | **NOT LOGGED** in the project; the Ollama log shows `RTX 3050 Laptop GPU, compute capability 8.6`, total VRAM 4.0 GiB, 8 threads, CUDA backend `cuda_v13` | `ollama_clean_index.log` |

## 7. Second-coder and blind-grading materials

Command: `python evidence_for_paper.py` (section 7). All sampling uses `random.Random(12345)`.

**7a. Error-analysis second-coder sheet.** `error_analysis_second_coder_BLIND.csv`: 15 cases = `random.Random(12345).sample(rows, 15)` over the 42 rows of `error_analysis_v3.csv` in file order (no row has status REMOVED). Columns: case_id, question, key, model_final_answer, model_response_text (the wrong RAG-3 answer of the run in which the question was broken: run A unless it was broken only in the repeat run), plus two neutral context columns not in your list: `retrieved_passages_shown_to_model` (the coder needs it to decide the passage-copying category) and `closed_book_final_answer_same_run`. Delete either column if you do not want them. No category, no status, no first-coder note. Definitions: `error_analysis_category_definitions.md`.
**7b.** `error_analysis_second_coder_KEY.csv`: same case_ids, with `question_id`, the run shown and the first coder's category (code and meaning). The first coder is the AI agent (column `coded_by`), so agreement measures a second human coder against the agent, not two humans. Kappa: `agreement.py` has `kappa(a, b)`; or `cohen_kappa_score`. With 15 cases and about ten categories the kappa will be unstable; consider also reporting raw agreement.
**7c.** `paper_tests/T2_grading_sheet_BLIND.csv` is **not** the requested sheet: it has 100 items and no labels shown, but it was drawn with `random.Random(42)` (not 12345), stratified by stored label (50 correct / 35 incorrect / 15 partial), and 8 of its 100 items are from the untrained model (the rest are fine-tuned models). It stays as it is. I built a new sheet: `grading_blind_sheet_100_BLIND.csv` (columns as in T2: item, question, reference_answer, model_response (last 2,000 characters), your_label) and `grading_blind_sheet_100_KEY.csv` (item, run_id, question_id, condition, run, source file, stored label, final label).
* Pool: every Qwen3-1.7B untrained answer behind H1-H3 (closed book and RAG-3; greedy stored run, and thinking seeds 42, 7, 13) = 1680 rows, sorted by `run_id`, simple random sample of 100, no stratification and no use of labels. Mix in the sample: greedy/closed_book 14, greedy/rag_k3 6, thinking/closed_book 39, thinking/rag_k3 41. Final labels in the sample: correct 85, incorrect 13, partial 2.
* The reference answers shown are the current V5 keys (CH8_Q013 and CH9_Q009 corrected). A human grader should apply the rules at the top of `grade_new.py` (judge only the `Final answer:` line; no final line = incorrect; partial = some parts right).
* Agreement script: `agreement.py` reads `paper_tests/T2_*`; for this sheet compute kappa between `your_label` and `final_label` (or `stored_label`) with the same `kappa()` function.

## 8. EXPLORATORY: H1-H4 without the four questions with damaged wording or corrected keys

Excluded (n = 206 remain): C10_MATH_CH2_Q011 (runs used "product 5" instead of sqrt 5), C10_MATH_CH8_Q009 (runs used tan A = 1/3), C10_MATH_CH8_Q013 (damaged question text, corrected key), C10_MATH_CH9_Q009 (corrected key). Final labels (`known_all.json`), same data, definitions, sign-flip permutation (10,000), bootstrap (5,000, `Random(12345)` per test) and Holm over the four as in section 1 of `statistical_analysis_v3_final_labels.md`. Not part of the primary analysis. Command: `python h1_h4_exclusion.py` (reuses the code of `run_phase4_analysis.py` up to the primary-family definitions; the "all 210" columns reproduce FINAL_NUMBERS rows 1, 2, 4, 5).

| Hypothesis | All 210: estimate [95% CI], p, Holm | Excluding the 4 (n = 206): estimate [95% CI], p, Holm |
|---|---|---|
| H1 thinking (3 seeds) minus greedy, closed | +17.6 [+12.2, +23.0], .0001, .0004 | +18.0 [+12.5, +23.6], .0001, .0004 |
| H2 RAG-3 minus closed, greedy (stored run) | -11.0 [-17.1, -4.8], .0011, .0033 | -10.7 [-17.0, -4.4], .0016, .0045 |
| H3 RAG-3 minus closed, thinking (3 seeds) | -3.7 [-6.5, -0.8], .0198, .0198 | -3.6 [-6.5, -0.6], .0217, .0217 |
| H4 No-labels minus Plain SFT retrieval effect | +7.5 [+3.1, +12.2], .0015, .0033 | +7.6 [+3.1, +12.2], .0015, .0045 |

Variant (two-run greedy baseline for H2): all 210 -9.8, p .0007; excluding -9.5 [-15.3, -3.6], p .0027.

Result: no estimate moves by more than 0.4 points, no CI changes its verdict, and all four tests stay significant after Holm (largest Holm p .0217, H3). No conclusion changes.
