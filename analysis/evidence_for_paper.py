"""Builds EVIDENCE_FOR_PAPER.md and the second-coder / blind-grading sheets. CPU only; read-only on results, labels, benchmark, index.
Run from ncert_pilot/ in env `rag`:   python evidence_for_paper.py
(Section 4 also needs evidence_retrieval.json, written by `python evidence_retrieval.py` with Ollama running CPU-only.)
Writes: EVIDENCE_FOR_PAPER.md, error_analysis_second_coder_BLIND.csv, error_analysis_second_coder_KEY.csv, error_analysis_category_definitions.md,
        grading_blind_sheet_100_BLIND.csv, grading_blind_sheet_100_KEY.csv"""
import csv, json, os, random, re, statistics as st, struct, glob, collections
from grade_new import key_of
V5 = "benchmark/benchmark_ch1_14_210q_experiment_FINAL_V5.csv"; V7 = "benchmark/benchmark_ch1_14_210q_experiment_FINAL_V7.csv"
def rd(f): return list(csv.DictReader(open(f, newline="", encoding="utf-8-sig")))
def wr(f, rows, cols):
    w = csv.DictWriter(open(f, "w", newline="", encoding="utf-8-sig"), fieldnames=cols); w.writeheader(); w.writerows(rows)
b5 = {r["question_id"]: r for r in rd(V5)}; b7 = {r["question_id"]: r for r in rd(V7)}
K = {(q, a): l for q, a, l in json.load(open("known_all.json", encoding="utf-8"))}
out = ["# EVIDENCE_FOR_PAPER", "",
       "Generated 2026-11-30 by `python evidence_for_paper.py` (CPU only). Read-only on results, labels, benchmark and index. No paper text. Anything not logged is marked **NOT LOGGED** and is not estimated.",
       "Latency (`latency_s`) is wall-clock time of the Ollama chat call(s) measured by the run script (`time.time()` around the request; includes the client round trip, about 2 s per request on this machine, and for forced runs both calls). Closed book, so no retrieval time. All runs were on the RTX 3050 laptop; runs happened on different days and the machine was not otherwise controlled, so differences of a few percent between rows are not meaningful.", ""]

# ------------------------------------------------------------------ 1
def lat_tok(rows):
    lat = [float(r["latency_s"]) for r in rows if r.get("latency_s") not in ("", None)]
    tk = [float(r["output_tokens"]) for r in rows if r.get("output_tokens") not in ("", None)]
    th = [float(r["thinking_tokens"]) for r in rows if r.get("thinking_tokens") not in ("", None)]
    return lat, tk, th
T1 = []
def add1(label, f, flt, seeds, note, cmd_extra=""):
    rows = [r for r in rd(f) if flt(r)]
    lat, tk, th = lat_tok(rows)
    T1.append((label, f, seeds, len(rows), st.mean(lat) if lat else None, st.median(lat) if lat else None, len(lat), st.mean(tk) if tk else None, len(tk), note))
fr = "eval_rev_forcing.csv"
for b in ("1024", "2048", "4096"):
    add1(f"Forced thinking budget {b} (closed book, separate sampled run)", fr, lambda r, b=b: r["budget"] == b and r["condition"] == "closed_book", "42", "num_ctx 10,240; two calls (thinking, then answer); output_tokens = thinking + answer tokens")
tr = "eval_think_recite_seed42.csv"
add1("Thinking, unforced, 7,168 cap (D) seed 42", tr, lambda r: r["mode"] == "think" and r["condition"] == "closed_book", "42", "num_ctx 8,192")
add1("Thinking, unforced (D) seed 7", "experiments/E6_thinking_rag_recite/eval_think_extra_seed7.csv", lambda r: r["condition"] == "closed_book", "7", "num_ctx 8,192")
add1("Thinking, unforced (D) seed 13", "experiments/E6_thinking_rag_recite/eval_think_extra_seed13.csv", lambda r: r["condition"] == "closed_book", "13", "num_ctx 8,192")
dall = [r for f, fl in ((tr, lambda r: r["mode"] == "think" and r["condition"] == "closed_book"), ("experiments/E6_thinking_rag_recite/eval_think_extra_seed7.csv", lambda r: r["condition"] == "closed_book"), ("experiments/E6_thinking_rag_recite/eval_think_extra_seed13.csv", lambda r: r["condition"] == "closed_book")) for r in rd(f) if fl(r)]
lat, tk, _ = lat_tok(dall); T1.append(("Thinking, unforced (D), seeds 42+7+13 pooled", "the three files above", "42, 7, 13", len(dall), st.mean(lat), st.median(lat), len(lat), st.mean(tk), len(tk), "pooled rows"))
add1("No thinking, greedy, stored run (A)", "experiments/E2_finetune_formats_seed42/eval_v2.csv", lambda r: r["model"] == "qwen3-ncert-base" and r["condition"] == "closed_book", "greedy (temperature 0, seed 42)", "num_ctx 8,192, 1,024-token cap; output_tokens NOT LOGGED in this file")
add1("No thinking, greedy, repeat run (A')", "eval_rev_greedy_repeat.csv", lambda r: r["condition"] == "closed_book", "greedy (temperature 0, seed 42)", "num_ctx 8,192, 1,024-token cap")
add1("No thinking, sampled, 1,024 cap (B)", "eval_nothink_temp06_seed42.csv", lambda r: r["condition"] == "closed_book", "42", "temperature 0.6, num_ctx 8,192")
add1("No thinking, sampled, 7,168 cap (C) seed 42", "eval_rev_budget.csv", lambda r: r["condition"] == "closed_book", "42", "num_ctx 8,192")
add1("No thinking, sampled, 7,168 cap (C) seed 7", "eval_rev_budget_s7_13.csv", lambda r: r["condition"] == "closed_book" and r["seed"] == "7", "7", "")
add1("No thinking, sampled, 7,168 cap (C) seed 13", "eval_rev_budget_s7_13.csv", lambda r: r["condition"] == "closed_book" and r["seed"] == "13", "13", "")
call = [r for f, fl in (("eval_rev_budget.csv", lambda r: r["condition"] == "closed_book"), ("eval_rev_budget_s7_13.csv", lambda r: r["condition"] == "closed_book")) for r in rd(f) if fl(r)]
lat, tk, _ = lat_tok(call); T1.append(("No thinking, sampled, 7,168 cap (C), seeds 42+7+13 pooled", "eval_rev_budget.csv + eval_rev_budget_s7_13.csv", "42, 7, 13", len(call), st.mean(lat), st.median(lat), len(lat), st.mean(tk), len(tk), "pooled rows"))
out += ["## 1. Time per answer and tokens per answer, closed book (Qwen3-1.7B, 210 questions per seed)", "",
        "Source files are raw run files in `ncert_pilot/` (the same rows are in `results_v2/*_annotated.csv`). Command for every row of this table: `python evidence_for_paper.py` (section 1; the means are `statistics.mean` over the column `latency_s` / `output_tokens`).", "",
        "| Configuration | Seeds | Source file | Rows | Mean latency (s) | Median (s) | Mean output tokens | Notes |", "|---|---|---|---|---|---|---|---|"]
for label, f, seeds, n, ml, md, nl, mt, nt, note in T1:
    out.append(f"| {label} | {seeds} | `{f}` | {n} (latency n={nl}) | {ml:.2f} | {md:.1f} | " + (f"{mt:.0f} (n={nt})" if mt is not None else "**NOT LOGGED**") + f" | {note} |")
out += ["", "The unforced thinking runs (D) have no token cap other than 7,168; the forced runs cap only the thinking part (1,024, 2,048 or 4,096) and then ask for the answer in a second call, so their latency includes both calls. Prompt-evaluation time and generation time are not stored separately in any CSV (**NOT LOGGED**; only `prompt_tokens`, `output_tokens` and total `latency_s`).", ""]

# ------------------------------------------------------------------ 2
pb = rd("benchmark/benchmark_perturbed_v1.csv")
chg = collections.Counter(r["answer_changed"] for r in pb)
def is_label(a):
    a = a.strip().strip(".")
    return bool(re.fullmatch(r"[A-D]", a) or a.lower() in ("yes", "no", "true", "false") or not re.search(r"\d", a))
lab_chg = [r for r in pb if r["answer_changed"] == "yes" and is_label(r["original_reference_answer"]) and is_label(r["reference_answer"])]
by_kind = collections.Counter("MCQ letter" if re.fullmatch(r"[A-D]", r["reference_answer"].strip().strip(".")) else ("yes/no" if r["reference_answer"].strip().strip(".").lower() in ("yes", "no") else "classification word") for r in lab_chg)
pa = [r for r in rd("eval_perturbed_seed42_annotated.csv") if r["correctness_manual"] != "correct"]
def nums(s): return set(re.findall(r"-?\d+(?:\.\d+)?", (s or "").replace(",", "")))
pbi = {r["question_id"]: r for r in pb}
rep = []
for r in pa:
    b = pbi[r["question_id"]]; fa = (r["final_answer_extracted"] or "").strip()
    orig, new = b["original_reference_answer"].strip(), b["reference_answer"].strip()
    same_letter = bool(re.fullmatch(r"[A-D]", orig)) and bool(re.fullmatch(r"\(?([A-D])\)?\.?", fa, re.I)) and fa.strip("().").upper() == orig
    uniq = nums(orig) - nums(new)
    same_nums = bool(uniq) and uniq <= nums(fa)
    ratio = orig.replace(" ", "").rstrip(".") == fa.replace(" ", "").rstrip(".")
    if same_letter or same_nums or ratio: rep.append((r["question_id"], r["mode"], r["condition"], orig, new, fa))
cnt = collections.Counter(r["correctness_manual"] for r in pa)
allp = rd("eval_perturbed_seed42_annotated.csv")
out += ["## 2. Perturbed set (`benchmark/benchmark_perturbed_v1.csv`)", "",
        "Command: `python evidence_for_paper.py` (section 2). Files: `benchmark/benchmark_perturbed_v1.csv` (column `answer_changed`), `eval_perturbed_seed42_annotated.csv` (graded answers; labels are the stored ones from `grade_perturbed.py`, not re-derived from `known_all.json`).", "",
        "| Quantity | Value | Source |", "|---|---|---|",
        f"| Questions | {len(pb)} | benchmark_perturbed_v1.csv |",
        f"| `answer_changed` = yes / no | {chg['yes']} / {chg['no']} (the one unchanged: {', '.join(r['question_id'] for r in pb if r['answer_changed']=='no')}) | column `answer_changed` |",
        f"| Questions whose answer is a label (class word, yes/no or MCQ letter) and changed | {len(lab_chg)}: " + ", ".join(f"{k} {v}" for k, v in by_kind.items()) + " | `original_reference_answer` vs `reference_answer` (rule: neither contains a digit, or it is a single option letter A-D or yes/no) |",
        f"| Who changes category | " + "; ".join(f"{r['question_id'][9:-2]} ({r['original_reference_answer'].strip('.')} → {r['reference_answer'].strip('.')})" for r in lab_chg) + " | same |",
        "| \"Category change\" definition | **NOT LOGGED.** The file has no category-change column and `make_perturbed_benchmark.py` does not define one. Under the rule above the count is 7 (classification words 3, yes/no 2, MCQ letters 2). The paper's \"five\" matches classification words plus yes/no flips (3 + 2) and leaves out the two MCQ letter changes. State the definition used. | |", "",
        "Recomputation of \"34 answers on the changed set that were not fully correct, only two repeated the original textbook answer\":", "",
        f"* Answers on the changed set: {len(allp)} (67 questions × 4 conditions: no thinking and thinking, closed book and RAG-3; seed 42).",
        f"* Not 'correct' (stored label): **{len(pa)}** = {cnt['incorrect']} incorrect + {cnt['partial']} partial. So \"34\" holds, and it counts all four conditions together (no-think closed 11, no-think RAG-3 18, thinking closed 2, thinking RAG-3 3).",
        f"* Final answers that repeat the original answer (original key's unique numbers, or the same option letter, or the same ratio, appear in the model's final answer): **{len(rep)}**: " + "; ".join(f"{q[9:]} ({m}, {c}): original `{o}`, new key `{n}`, model `{a[:30]}`" for q, m, c, o, n, a in rep) + ". I also looked at all 34 final answers (printed next to the original and new keys); no others repeat the original answer. So \"2\" holds.",
        "* Caveat: both repeats are no-thinking RAG-3 answers; the other 32 wrong answers are other errors (e.g. CH3_Q005_P says the lines are coincident).", ""]

# ------------------------------------------------------------------ 3
o5 = collections.Counter(r["question_origin"] for r in b5.values()); o7 = collections.Counter(r["question_origin"] for r in b7.values())
diff_origin = sorted(q for q in b5 if b5[q]["question_origin"] != b7[q]["question_origin"])
qt = collections.Counter(r["question_type"] for r in b7.values())
ver7 = collections.Counter(r["verification_status"] for r in b7.values())
sec_by_ch = collections.Counter(re.search(r"CH(\d+)", q).group(1) for q, r in b7.items() if r["question_origin"] == "summary")
out += ["## 3. Composition of the 210 questions", "",
        "Command: `python evidence_for_paper.py` (section 3). Column: `question_origin` (`exercise` = from a chapter exercise, checked against the NCERT Answers/Hints; `summary` = from the chapter text, checked against the chapter PDF). The column `verification_status` agrees with it.", "",
        "| File | exercise | summary (chapter-text / concept) | Note |", "|---|---|---|---|",
        f"| `{V5}` (the file every run used) | {o5['exercise']} | {o5['summary']} | |",
        f"| `{V7}` (release version) | {o7['exercise']} | {o7['summary']} | the four questions that changed class: {', '.join(diff_origin)} (CH2_Q001-Q003, Q015; V7 report: chapter-text questions that had been labelled exercise) |", "",
        f"The paper's 193 / 17 is the V7 count. The runs were made on V5 (197 / 13). For the four relabelled questions the question text is identical in V5 and V7; the key is identical for three and differs only in typography for CH2_Q015 (`alphabeta` vs `alpha*beta`). `question_type` in V7 (a different column): " + ", ".join(f"{k} {v}" for k, v in qt.most_common()) + ". 'Concept question' in the paper = `question_origin` = summary, not `question_type` = conceptual.",
        "", "Questions where V7 differs from what the runs used (column `release_note` in the V7 file, plus the 2026-11-30 key fixes applied to the V5 file only; backup `backups_2026-11-30/benchmark_ch1_14_210q_experiment_FINAL_V5_BEFORE_keyfix.csv`):", ""] + [f"* {q}: {r['release_note'][:230]}" for q, r in b7.items() if r["release_note"]] + ["* CH8_Q013 and CH9_Q009 keys in the V5 file were corrected on 2026-11-30 (`key_relabel_log.csv`); runs graded under the corrected keys (`known_all.json` relabelled).", ""]

# ------------------------------------------------------------------ 4
ev = json.load(open("evidence_retrieval.json"))
def logged(f, model, cond, seed=None):
    rows = [r for r in rd(f) if r["model"] == model and r["condition"] == cond and (seed is None or r["seed"] == seed)]
    return collections.Counter(r["gold_in_top_k"] for r in rows)
lo = {k: logged("results_v2/eval_v2_annotated.csv", "qwen3-ncert-base", f"rag_k{k}") for k in (1, 3, 5)}
lc3 = logged("results_v2/eval_rev_clean_index_rag3_annotated.csv", "qwen3-ncert-base", "rag_k3", "42")
so, sc = ev["old"]["stats"], ev["clean"]["stats"]
pct = lambda a, b: f"{100*a/b:.1f}%"
out += ["## 4. Retrieval recall of the gold chunk", "",
        "Gold chunk = chunk whose text covers at least 60% of the words of `gold_evidence_text` (V5 file, `common.find_gold_chunks`, as in `run_pilot.py` / `run_revision.py`); computed separately for each index, so the 'gold' set differs between the 727-chunk and the 721-chunk index. Query = the question text; embedding = Ollama `all-minilm`; Chroma cosine; top 5 once, sliced to 1 and 3.", "",
        "Commands: logged values: `python evidence_for_paper.py` (section 4, counts of `gold_in_top_k` in `results_v2/eval_v2_annotated.csv` and `results_v2/eval_rev_clean_index_rag3_annotated.csv`). Recomputed values: `CUDA_VISIBLE_DEVICES=-1 OLLAMA_HOST=127.0.0.1:11435 ollama serve` (CPU only, stopped afterwards) then `python evidence_retrieval.py` -> `evidence_retrieval.json`.", "",
        "| Index | Basis | n/a (no gold chunk) | Questions with a gold chunk | Hit@1 | Hit@3 | Hit@5 |", "|---|---|---|---|---|---|---|",
        f"| old (`chroma_db`, 727 chunks) | **logged** in the run files, denominator 210 | {lo[3]['n/a']} | 205 | {lo[1]['yes']}/210 = {pct(lo[1]['yes'],210)} | {lo[3]['yes']}/210 = {pct(lo[3]['yes'],210)} | {lo[5]['yes']}/210 = {pct(lo[5]['yes'],210)} |",
        f"| old | logged, denominator = questions with a gold chunk | | 205 | {lo[1]['yes']}/205 = {pct(lo[1]['yes'],205)} | {lo[3]['yes']}/205 = {pct(lo[3]['yes'],205)} | {lo[5]['yes']}/205 = {pct(lo[5]['yes'],205)} |",
        f"| old | recomputed on CPU, denominator 205 | {so['n_no_gold']} | {so['n_with_gold']} | {so['hit@1']}/205 = {pct(so['hit@1'],205)} | {so['hit@3']}/205 = {pct(so['hit@3'],205)} | {so['hit@5']}/205 = {pct(so['hit@5'],205)} |",
        f"| clean (`chroma_db_clean`, 721 chunks) | **logged** top 3 only (seed-42 rows), denominator 210 | {lc3['n/a']} | {sc['n_with_gold']} | NOT LOGGED | {lc3['yes']}/210 = {pct(lc3['yes'],210)} | NOT LOGGED |",
        f"| clean | logged top 3, denominator = questions with a gold chunk | | {sc['n_with_gold']} | | {lc3['yes']}/{sc['n_with_gold']} = {pct(lc3['yes'],sc['n_with_gold'])} | |",
        f"| clean | recomputed on CPU, denominator {sc['n_with_gold']} | {sc['n_no_gold']} | {sc['n_with_gold']} | {sc['hit@1']}/{sc['n_with_gold']} = {pct(sc['hit@1'],sc['n_with_gold'])} | {sc['hit@3']}/{sc['n_with_gold']} = {pct(sc['hit@3'],sc['n_with_gold'])} | {sc['hit@5']}/{sc['n_with_gold']} = {pct(sc['hit@5'],sc['n_with_gold'])} |",
        f"| clean | recomputed, denominator 210 | | | {pct(sc['hit@1'],210)} | {pct(sc['hit@3'],210)} | {pct(sc['hit@5'],210)} |", "",
        f"Reproduction check of the CPU recomputation against the logged GPU runs: old index, top-3 chunk ids identical for {so['logged_top3_ids_reproduced']}/210 questions and gold sets for {so['logged_gold_sets_reproduced']}/210; clean index, top-3 ids {sc['logged_top3_ids_reproduced']}/210 and gold sets {sc['logged_gold_sets_reproduced']}/210; largest difference in a logged similarity score {max(so['max_abs_score_diff_top3'], sc['max_abs_score_diff_top3']):.4f}. The one old-index top-3 difference is a near-tie (CH3_Q013: ranks 4 and 5 swap; CH13_Q015, CH14_Q012 differ only at ranks 3-5 by 0.0001), so the recomputed old Hit@3 is 156 against the logged 157. **Use the logged numbers for the old index (125 / 157 / 177 of 205 = 61.0% / 76.6% / 86.3%) and say the clean-index Hit@1 and Hit@5 are recomputed (CPU) values.**",
        "The earlier paper line \"61%, 77% and 86%\" is the old-index logged value on the 205 questions that have a gold chunk; `paper_tests/T6_retrieval_quality.txt` gives 59.5 / 74.8 / 84.3 with denominator 210.", ""]

# ------------------------------------------------------------------ 5
ws = json.load(open("worked_solutions.json", encoding="utf-8")); wsv = list(ws.values())
ex = json.load(open("exemplar_all_questions.json", encoding="utf-8"))
vh = collections.Counter((x["verified"], x["hinted"]) for x in wsv)
nlines = {n: sum(1 for _ in open(n + ".jsonl", encoding="utf-8")) for n in ("train_plain_sft", "train_raft", "train_con", "train_trust_align", "train_method_nolabels", "train_method_grounded")}
def hdr(p):
    b = open(p, "rb"); n = struct.unpack("<Q", b.read(8))[0]; return json.loads(b.read(n))
h = hdr("adapters/qwen3_1.7b_plain_sft/adapter_model.safetensors")
npar = sum(__import__("math").prod(v["shape"]) for k, v in h.items() if k != "__metadata__")
cfg = json.load(open("adapters/qwen3_1.7b_plain_sft/adapter_config.json"))
steps = {}
for p in sorted(glob.glob("adapters*/*qwen3*/checkpoint-*/trainer_state.json")):
    t = json.load(open(p)); steps.setdefault(p.split("\\")[0].split("/")[0] + "/" + os.path.basename(os.path.dirname(os.path.dirname(p))), set()).add((t["max_steps"], t["global_step"]))
sizes = sorted({os.path.getsize(p) for p in glob.glob("adapters*/*qwen3*/adapter_model.safetensors")})
out += ["## 5. Training facts", "",
        "Command: `python evidence_for_paper.py` (section 5). Sources: `exemplar_all_questions.json`, `worked_solutions.json`, `train_*.jsonl`, `adapters*/*/checkpoint-*/trainer_state.json`, `adapters*/*/adapter_model.safetensors` header, `adapters/qwen3_1.7b_plain_sft/adapter_config.json`, `finetune_qlora.py`, `generate_solutions.py`.", "",
        "| Quantity | Value | Source |", "|---|---|---|",
        f"| NCERT Exemplar questions in the parsed set | {len(ex)} | `exemplar_all_questions.json` |",
        f"| Exemplar questions for which a worked solution was attempted | {len(wsv)} | `worked_solutions.json` |",
        f"| Solutions verified against the Exemplar answer | {vh[(True, False)] + vh[(True, True)]} (= number of lines in `train_plain_sft.jsonl`: {nlines['train_plain_sft']}) | `worked_solutions.json` field `verified` |",
        f"| of which written with the answer as a hint (`hinted` = True) | {vh[(True, True)]} (verified without hint {vh[(True, False)]}; failed {vh[(False, False)] + vh[(False, True)]}) | `worked_solutions.json`; `generate_solutions.py` marks hinted solutions |",
        f"| Training examples per style | Plain SFT {nlines['train_plain_sft']}; RAFT / CoN / Trust-Align / No-labels / Ours {nlines['train_raft']} each | line counts of `train_*.jsonl` |",
        f"| Optimiser steps | Plain SFT 1 epoch: " + ", ".join(f"{a}" for a in sorted({s[0] for k, v in steps.items() if 'plain_sft' in k and '4ep' not in k for s in v})) + "; Passage styles (No-labels etc.), 1 epoch: " + ", ".join(f"{a}" for a in sorted({s[0] for k, v in steps.items() if 'nolabels' in k for s in v})) + "; Plain SFT 4-epoch control: " + ", ".join(f"{a}" for a in sorted({s[0] for k, v in steps.items() if '4ep' in k for s in v})) + " | `max_steps` in `trainer_state.json` of the saved checkpoints (seeds 42, 7, 13) |",
        f"| Batch / accumulation / max length / learning rate | 1 × 8 = 8; 2,048; 2e-4 (script defaults; the paper runs used `--epochs 1`) | `finetune_qlora.py` argparse defaults (epochs default 3, runs used 1 per README) |",
        f"| LoRA | rank {cfg['r']}, alpha {cfg['lora_alpha']}, dropout {cfg.get('lora_dropout')}, target modules {', '.join(cfg['target_modules'])} | `adapter_config.json` |",
        f"| Trainable (adapter) parameters | {npar:,} (all {', '.join(sorted(set(v['dtype'] for k, v in h.items() if k != '__metadata__')))}) | safetensors header of `adapter_model.safetensors` |",
        f"| Adapter size on disk | {', '.join(f'{s:,} bytes' for s in sizes)} = {sizes[0]/1e6:.1f} MB ({sizes[0]/2**20:.1f} MiB) for every Qwen3 adapter | file sizes |",
        "| Trainable share of all weights (\"about 0.9%\") | **NOT LOGGED** (no total-parameter count is stored; 17.43 M is 1.0% of a nominal 1.7 B and 0.86% of 2.03 B; state the denominator you use) | |",
        "| GPU memory during training (\"1.84 GB after model load\") | **NOT LOGGED in a run log.** `finetune_qlora.py` prints it (line 215) but the training stdout was not kept. The number appears only in a note: `handoff/docs/novelty_check_and_research_questions.md` line 71. | |",
        "| Training time per model (\"5.0 to 6.7 h\") | **NOT LOGGED in a run log**: `trainer_state.json` has no timestamps and no `train_runtime`. Appears only in the same note. | |",
        "| Benchmark/training overlap | `benchmark/leakage_check.csv` (n-gram check, produced when the benchmark was built; not re-run here) | |", ""]

# ------------------------------------------------------------------ 6
def thr(label, f, flt):
    rows = [r for r in rd(f) if flt(r)]
    s_tok = sum(float(r["output_tokens"]) for r in rows); s_lat = sum(float(r["latency_s"]) for r in rows)
    return label, f, len(rows), s_tok / s_lat
tp = [thr("Thinking, unforced (D) seeds 42, 7, 13 pooled, closed book", None, None)] if False else []
rows_d = dall
thr_rows = [("Thinking, unforced (D), seeds 42+7+13, closed book", "the three D files", len(rows_d), sum(float(r["output_tokens"]) for r in rows_d) / sum(float(r["latency_s"]) for r in rows_d))]
for label, f, flt in (("Thinking, unforced (D), seed 42, RAG-3", tr, lambda r: r["mode"] == "think" and r["condition"] == "rag_k3"),
                      ("No thinking, sampled 7,168 (C), seeds 42+7+13, closed book", None, None), ("No thinking, greedy repeat (A'), closed book", "eval_rev_greedy_repeat.csv", lambda r: r["condition"] == "closed_book")):
    if f is None: rows = call
    else: rows = [r for r in rd(f) if flt(r)]
    thr_rows.append((label, f or "eval_rev_budget.csv + eval_rev_budget_s7_13.csv", len(rows), sum(float(r["output_tokens"]) for r in rows) / sum(float(r["latency_s"]) for r in rows)))
out += ["## 6. Tokens per second and GPU memory, Qwen3-1.7B (q8_0), num_ctx 8,192", "",
        "Command: `python evidence_for_paper.py` (section 6). Throughput is **end-to-end** (sum of `output_tokens` ÷ sum of `latency_s`), so it includes prompt evaluation, the HTTP round trip and, for forced runs, two calls. Ollama's own `eval_duration` / `eval_count` timing is **NOT LOGGED** in any CSV.", "",
        "| Configuration | Source | Rows | Output tokens per second (end-to-end) |", "|---|---|---|---|"]
out += [f"| {l} | `{f}` | {n} | {v:.1f} |" for l, f, n, v in thr_rows]
out += ["", "GPU memory at num_ctx 8,192 (from logs only):", "",
        "| Item | Value | Source |", "|---|---|---|",
        "| `ollama ps` for `qwen3-ncert-base-think` | 3.2 GB, 100% GPU, context 8192 | `experiments/E6_thinking_rag_recite/probe_log2.txt` lines 5-6 |",
        "| Ollama load log for `qwen3-ncert-base` (clean-index run, 2026-11-30 01:08:14) | model weights 1.7 GiB on GPU + 315.3 MiB on CPU (the embedding table), KV cache 896.0 MiB, compute graph 98.0 MiB (GPU) + 4.0 MiB (CPU); total memory 3.0 GiB; all 29 of 29 layers offloaded to the GPU; KvSize 8192, flash attention enabled | `ollama_clean_index.log` lines 892-915 |",
        "| Measured GPU use (nvidia-smi) at num_ctx 8,192 | **NOT LOGGED.** The only nvidia-smi-style reading in the logs is 3,250 of 4,096 MiB at num_ctx **10,240** (forcing smoke test, `ollama ps` 100% GPU) | `revision_execution_log.md`, 2026-11-28 table, row 21:03-21:07 |",
        "| Hardware lines (CPU, RAM, OS build, driver, CUDA version) | **NOT LOGGED** in the project; the Ollama log shows `RTX 3050 Laptop GPU, compute capability 8.6`, total VRAM 4.0 GiB, 8 threads, CUDA backend `cuda_v13` | `ollama_clean_index.log` |", ""]

# ------------------------------------------------------------------ 7a
ea = rd("error_analysis_v3.csv"); ea = [r for r in ea if not r["status_v3"].startswith("REMOVED")]
raw = {x["question_id"]: x for x in json.load(open("error_analysis_raw.json", encoding="utf-8"))}
v2 = {(r["question_id"], r["condition"]): r for r in rd("results_v2/eval_v2_annotated.csv") if r["model"] == "qwen3-ncert-base"}
rng = random.Random(12345); pick = rng.sample(ea, 15)
blind, key = [], []
for i, r in enumerate(pick, 1):
    q = r["question_id"]; x = raw[q]; run = "A2" if x["broken_in_A2"] and not x["broken_in_A"] else "A"
    resp = x["rag_response_A2"] if run == "A2" else x["rag_response_A"]; fin = x["rag_final_A2"] if run == "A2" else x["rag_final_A"]
    cid = f"S{i:02d}"
    blind.append({"case_id": cid, "question": b5[q]["question"], "key": b5[q]["reference_answer"], "model_final_answer": fin, "model_response_text": resp,
                  "retrieved_passages_shown_to_model": v2[(q, "rag_k3")]["context_text"], "closed_book_final_answer_same_run": x["closed_final_A"]})
    key.append({"case_id": cid, "question_id": q, "run_shown": "A (stored greedy RAG-3)" if run == "A" else "A2 (greedy repeat RAG-3)", "first_coder_category": r["category"], "first_coder_category_meaning": r["category_meaning"], "coded_by": r["coded_by"]})
wr("error_analysis_second_coder_BLIND.csv", blind, list(blind[0].keys())); wr("error_analysis_second_coder_KEY.csv", key, list(key[0].keys()))
CAT = {"E1": "wrong value: arithmetic or reasoning slip in a worked solution", "E2": "wrong value with no working shown", "E3": "final line gives only part of a multi-part answer (body may be right)",
       "E4": "verdict reversed (yes/no, true/false, classification, MCQ letter)", "E5": "wrong formula or method", "E7": "gives up / cannot be determined / unfinished",
       "E8": "grading fragile (key or question text problem)", "E9": "unknown / baseline instability", "E10": "expression or formula only, no value", "E11": "content taken from the retrieved passage (copied number or theorem)"}
open("error_analysis_category_definitions.md", "w", encoding="utf-8").write("\n".join(["# Error categories (as used by the first coder)", "",
    "Each case is a question that the model answered correctly closed book but wrongly with three retrieved passages (RAG-3), Qwen3-1.7B, no thinking, greedy. Assign ONE code to the wrong RAG-3 answer shown. Read the key, the model's final answer, its response text and, where needed, the retrieved passages. Codes are the first coder's; E6 was never used.", "",
    "| Code | Meaning |", "|---|---|"] + [f"| {k} | {v} |" for k, v in CAT.items()] + ["",
    "Rules the first coder followed: judge the line starting 'Final answer:' against the key (as in grading); use E3 only when the body is right for all parts and the final line gives only some; use E11 only when a number or statement in the answer is visibly taken from a retrieved passage and is wrong for the question; use E9 only when the closed-book answer in the other greedy run is also wrong or unstable; use E1 when the working is shown and contains the slip; use E2 when there is no working. The 'closed_book_final_answer_same_run' column is the closed-book answer of the same greedy run.",
    "", "Kappa: `sklearn.metrics.cohen_kappa_score(first, second)` or the `kappa()` function in `agreement.py`, with the first-coder column from the KEY file."]))

# ------------------------------------------------------------------ 7c
POOL = []
spec = [("results_v2/eval_v2_annotated.csv", lambda r: r["model"] == "qwen3-ncert-base" and r["condition"] in ("closed_book", "rag_k3"), "greedy (A, stored)"),
        ("results_v2/eval_think_recite_seed42_annotated.csv", lambda r: r["model"] == "qwen3-ncert-base-think" and r["condition"] in ("closed_book", "rag_k3"), "thinking seed 42"),
        ("results_v2/eval_think_extra_seed7_annotated.csv", lambda r: r["condition"] == "closed_book", "thinking seed 7"), ("results_v2/eval_think_extra_seed13_annotated.csv", lambda r: r["condition"] == "closed_book", "thinking seed 13"),
        ("results_v2/eval_think_rag3_seed7_annotated.csv", lambda r: r["condition"] == "rag_k3", "thinking seed 7"), ("results_v2/eval_think_rag3_seed13_annotated.csv", lambda r: r["condition"] == "rag_k3", "thinking seed 13")]
for f, fl, tag in spec:
    for r in rd(f):
        if fl(r): r["_src"] = f; r["_tag"] = tag; POOL.append(r)
POOL.sort(key=lambda r: r["run_id"])
rng2 = random.Random(12345); pk = rng2.sample(POOL, 100)
sheet, skey = [], []
for i, r in enumerate(pk, 1):
    b = b5[r["question_id"]]
    sheet.append({"item": i, "question": b["question"], "reference_answer": b["reference_answer"], "model_response": r["model_response"][-2000:], "your_label (correct/partial/incorrect)": ""})
    fl_ = K.get((r["question_id"], key_of(r))); fl_ = {"c": "correct", "p": "partial", "i": "incorrect"}.get(fl_, "NOT IN known_all")
    skey.append({"item": i, "run_id": r["run_id"], "question_id": r["question_id"], "condition": r["condition"], "mode_or_run": r["_tag"], "source_file": r["_src"], "stored_label": r["correctness_manual"], "final_label": fl_})
wr("grading_blind_sheet_100_BLIND.csv", sheet, list(sheet[0].keys())); wr("grading_blind_sheet_100_KEY.csv", skey, list(skey[0].keys()))
cond = collections.Counter(x["mode_or_run"].split()[0] + "/" + x["condition"] for x in skey); fl_c = collections.Counter(x["final_label"] for x in skey)
t2 = rd("paper_tests/T2_grading_key.csv"); t2b = rd("paper_tests/T2_grading_sheet_BLIND.csv")
out += ["## 7. Second-coder and blind-grading materials", "",
        "Command: `python evidence_for_paper.py` (section 7). All sampling uses `random.Random(12345)`.", "",
        "**7a. Error-analysis second-coder sheet.** `error_analysis_second_coder_BLIND.csv`: 15 cases = `random.Random(12345).sample(rows, 15)` over the 42 rows of `error_analysis_v3.csv` in file order (no row has status REMOVED). Columns: case_id, question, key, model_final_answer, model_response_text (the wrong RAG-3 answer of the run in which the question was broken: run A unless it was broken only in the repeat run), plus two neutral context columns not in your list: `retrieved_passages_shown_to_model` (the coder needs it to decide the passage-copying category) and `closed_book_final_answer_same_run`. Delete either column if you do not want them. No category, no status, no first-coder note. Definitions: `error_analysis_category_definitions.md`.",
        "**7b.** `error_analysis_second_coder_KEY.csv`: same case_ids, with `question_id`, the run shown and the first coder's category (code and meaning). The first coder is the AI agent (column `coded_by`), so agreement measures a second human coder against the agent, not two humans. Kappa: `agreement.py` has `kappa(a, b)`; or `cohen_kappa_score`. With 15 cases and about ten categories the kappa will be unstable; consider also reporting raw agreement.",
        f"**7c.** `paper_tests/T2_grading_sheet_BLIND.csv` is **not** the requested sheet: it has 100 items and no labels shown, but it was drawn with `random.Random(42)` (not 12345), stratified by stored label (50 correct / 35 incorrect / 15 partial), and {sum(1 for x in t2 if x['run_id'].startswith('qwen3-ncert-base|'))} of its 100 items are from the untrained model (the rest are fine-tuned models). It stays as it is. I built a new sheet: `grading_blind_sheet_100_BLIND.csv` (columns as in T2: item, question, reference_answer, model_response (last 2,000 characters), your_label) and `grading_blind_sheet_100_KEY.csv` (item, run_id, question_id, condition, run, source file, stored label, final label).",
        f"* Pool: every Qwen3-1.7B untrained answer behind H1-H3 (closed book and RAG-3; greedy stored run, and thinking seeds 42, 7, 13) = {len(POOL)} rows, sorted by `run_id`, simple random sample of 100, no stratification and no use of labels. Mix in the sample: " + ", ".join(f"{k} {v}" for k, v in sorted(cond.items())) + f". Final labels in the sample: " + ", ".join(f"{k} {v}" for k, v in fl_c.items()) + ".",
        "* The reference answers shown are the current V5 keys (CH8_Q013 and CH9_Q009 corrected). A human grader should apply the rules at the top of `grade_new.py` (judge only the `Final answer:` line; no final line = incorrect; partial = some parts right).",
        "* Agreement script: `agreement.py` reads `paper_tests/T2_*`; for this sheet compute kappa between `your_label` and `final_label` (or `stored_label`) with the same `kappa()` function.", ""]
open("EVIDENCE_FOR_PAPER.md", "w", encoding="utf-8").write("\n".join(out))
print("written", len(out), "lines;", len(rep), "repeats;", len(lab_chg), "label changes")
