"""
Thinking vs Retrieval vs Recitation (untrained Qwen3-1.7B, same weights as qwen3-ncert-base).

WHAT IT RUNS
  think  = Qwen3's own thinking mode switched ON (the model reasons inside <think>...</think>
           before answering). Everything else - weights, prompt, retrieval - is identical to
           the earlier runs. The empty "<think></think>" block in the template is replaced by an opened "<think>
"
           (prefill), so the model must start by thinking (Qwen's enable_thinking=True, forced).
  recite = the model first writes, from its own memory, the NCERT method/formulas the question
           needs (about 120 words, no solving), and that text is then given to it in the SAME
           prompt slot where retrieved textbook passages normally go. So "retrieve vs recite"
           differs only in WHERE the passage comes from (textbook index vs the model's memory).

PHASES (run from ncert_pilot/, Ollama running)
  python run_think_recite.py --probe      ~15-30 min. 14 questions (one per chapter), thinking on,
                                          closed book. Checks it works, fits in GPU, and prints
                                          how many hours the full runs will take.
  python run_think_recite.py --phase 1    thinking ON:  closed_book, rag_k3        (210 x 2)
  python run_think_recite.py --phase 2    recitations (written once, thinking off), then
                                          recite with thinking OFF and with thinking ON (210 x 2)
  Re-running resumes: finished rows are skipped. Ctrl+C is safe.

SETTINGS (fixed in advance - do not change between runs)
  thinking ON : temperature 0.6, top_p 0.95, top_k 20, min_p 0, seed 42 (Qwen's recommended
                settings; Qwen warns that greedy decoding makes thinking loop), num_ctx 8192,
                num_predict 7168 (4 GB GPU budget; Qwen recommends far more, so thinking that does
                not finish is logged as thinking_finished = no and counts as wrong).
  thinking OFF: identical to every earlier run (common.ollama_chat: temperature 0, seed 42,
                num_ctx 8192, num_predict 1024).

OUTPUT  eval_think_recite_seed42.csv  (same columns as run_pilot.py + thinking columns)
        recitations_seed42.csv        (the recited passages, for checking)
        Upload eval_think_recite_seed42.csv (and think_probe2.csv after the probe).
"""
import argparse
import csv
import datetime
import os
import re
import statistics
import subprocess
import sys
import time

import requests
import chromadb

from common import (PROMPT, NO_CONTEXT, OLLAMA_URL, format_passages, ollama_embed, ollama_chat,
                    find_gold_chunks, extract_final, auto_check)

BENCH = os.path.join("benchmark", "benchmark_ch1_14_210q_experiment_FINAL_V5.csv")
BASE = "qwen3-ncert-base"            # existing model, thinking OFF (empty think block)
THINK = "qwen3-ncert-base-think"     # same weights, thinking ON
MF_THINK = "Modelfile_base_think"

THINK_OPTS = {"temperature": 0.6, "top_p": 0.95, "top_k": 20, "min_p": 0.0}

RECITE_PROMPT = """You are helping a Class 10 student with NCERT Mathematics.

Write, from your own memory, the part of the NCERT Class 10 Mathematics textbook that a student
needs in order to solve the question below: the relevant definitions, formulas, theorems or
standard method. Write it as a short textbook passage of about 120 words.

Rules:
- Do NOT solve the question.
- Do NOT use the numbers from the question.
- Write only the textbook passage, nothing else.

Question:
{question}

Textbook passage:"""

FIELDS = [
    "run_id", "timestamp", "question_id", "question_type", "evidence_structure", "model",
    "condition", "retrieval_method", "top_k", "retrieved_chunk_ids", "retrieval_scores",
    "gold_chunk_ids_auto", "gold_in_top_k", "gold_rank", "distractor_eligible", "context_text", "prompt_tokens",
    "truncated", "model_response", "final_answer_extracted", "correctness_auto",
    "correctness_manual", "sufficient_evidence_used", "failure_type_manual",
    "latency_s", "notes",
    # extra columns for this experiment
    "mode", "seed", "thinking_text", "thinking_finished", "thinking_tokens_est", "output_tokens", "done_reason",
]


def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def is_true(v):
    return str(v or "").strip().lower() in {"true", "yes", "y", "1"}


# ---------------------------------------------------------------- model setup
def ensure_think_model():
    """Register qwen3-ncert-base-think = same GGUF as qwen3-ncert-base, thinking allowed."""
    have = subprocess.run(["ollama", "list"], capture_output=True, text=True).stdout
    if THINK in have:
        return
    show = subprocess.run(["ollama", "show", BASE, "--modelfile"], capture_output=True, text=True)
    if show.returncode != 0:
        sys.exit(f"Could not read {BASE} from Ollama:\n{show.stderr}")
    src = [l for l in show.stdout.splitlines() if l.startswith("FROM ")]
    if not src:
        sys.exit(f"No FROM line in `ollama show {BASE} --modelfile`. Send me its output.")
    mf = f'''{src[0]}

PARAMETER temperature 0.6
PARAMETER top_p 0.95
PARAMETER top_k 20
PARAMETER min_p 0
PARAMETER seed 42
PARAMETER num_ctx 8192
PARAMETER num_predict 7168
PARAMETER stop "<|im_end|>"
PARAMETER stop "<|im_start|>"

TEMPLATE """<|im_start|>user
{{{{ .Prompt }}}}<|im_end|>
<|im_start|>assistant
<think>
"""
'''
    open(MF_THINK, "w", encoding="utf-8").write(mf)
    print(f"Registering {THINK} from the same weights as {BASE} ...")
    if subprocess.run(["ollama", "create", THINK, "-f", MF_THINK]).returncode != 0:
        sys.exit("ollama create failed. Copy the error above and send it.")


# ---------------------------------------------------------------- calls
def chat_think(prompt, seed, num_ctx, num_predict):
    payload = {"model": THINK, "messages": [{"role": "user", "content": prompt}], "stream": False,
               "options": dict(THINK_OPTS, seed=seed, num_ctx=num_ctx, num_predict=num_predict)}
    t0 = time.time()
    r = requests.post(f"{OLLAMA_URL}/api/chat", json=payload, timeout=3600)
    r.raise_for_status()
    d = r.json()
    content = d["message"].get("content", "") or ""
    thinking = d["message"].get("thinking", "") or ""
    # The template ends with an opened <think> tag (prefill), so the output normally is
    # "...reasoning...</think> answer" with no opening tag. No "</think>" = not finished.
    if thinking:                                   # Ollama separated it already
        answer, closed = content, True
    elif "</think>" in content:
        thinking, answer = content.split("</think>", 1)
        closed = True
    else:                                          # never closed its thinking (ran out of tokens)
        thinking, answer, closed = content, "", False
    thinking = thinking.replace("<think>", "")
    finished = bool(thinking.strip()) and closed and bool(answer.strip())
    return (answer.strip(), thinking.strip(), finished, time.time() - t0,
            d.get("prompt_eval_count"), d.get("eval_count"), d.get("done_reason", ""))


def recite(q, cache, cache_path):
    qid = q["question_id"]
    if qid in cache:
        return cache[qid]
    text, lat, _, _ = ollama_chat(BASE, RECITE_PROMPT.format(question=q["question"]),
                                  seed=42, num_ctx=8192, num_predict=400)
    new = not os.path.exists(cache_path)
    with open(cache_path, "a", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["question_id", "recitation", "latency_s"])
        if new:
            w.writeheader()
        w.writerow({"question_id": qid, "recitation": text, "latency_s": round(lat, 2)})
    cache[qid] = text
    return text


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--probe", action="store_true")
    g.add_argument("--phase", choices=["1", "2", "all"])
    g.add_argument("--extra", nargs="+", choices=["closed_book", "rag_k1", "rag_k3", "rag_k5"],
                   help="thinking ON on just these conditions (extra seeds / retrieval depths)")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--num-ctx", type=int, default=8192)
    ap.add_argument("--num-predict", type=int, default=7168)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out", default="", help="output CSV name (default: the fixed names used so far)")
    ap.add_argument("--db", default="chroma_db")
    ap.add_argument("--collection", default="ncert")
    args = ap.parse_args()

    ensure_think_model()
    sfx = "" if args.seed == 42 else f"-s{args.seed}"
    out = args.out or ("think_probe2.csv" if args.probe else (
        f"eval_think_extra_seed{args.seed}.csv" if args.extra else f"eval_think_recite_seed{args.seed}.csv"))
    rec_path = "recitations_seed42.csv"

    qs = [q for q in read_csv(BENCH) if (q.get("question") or "").strip()]
    if args.probe:                                 # one question per chapter
        seen, pick = set(), []
        for q in qs:
            ch = re.search(r"CH\d+", q["question_id"]).group(0)
            if ch not in seen:
                seen.add(ch); pick.append(q)
        qs = pick
    if args.limit:
        qs = qs[:args.limit]

    # jobs: (model label, mode, condition)
    jobs = []
    if args.probe:
        jobs = [(THINK + sfx, "think", "closed_book")]
    if args.extra:
        jobs += [(THINK + sfx, "think", c) for c in args.extra]
    if args.phase in ("1", "all"):
        jobs += [(THINK + sfx, "think", "closed_book"), (THINK + sfx, "think", "rag_k3")]
    if args.phase in ("2", "all"):
        jobs += [(BASE, "nothink", "recite"), (THINK + sfx, "think", "recite")]

    col = chromadb.PersistentClient(path=args.db).get_collection(args.collection)
    embed_model = (col.metadata or {}).get("embed_model", "all-minilm")
    everything = col.get(include=["documents"])
    all_chunks = list(zip(everything["ids"], everything["documents"]))

    done = {r["run_id"] for r in read_csv(out)} if os.path.exists(out) else set()
    cache = {r["question_id"]: r["recitation"] for r in read_csv(rec_path)} if os.path.exists(rec_path) else {}
    new_file = not os.path.exists(out)
    fout = open(out, "a", newline="", encoding="utf-8-sig")
    w = csv.DictWriter(fout, fieldnames=FIELDS)
    if new_file:
        w.writeheader()

    lat_log, tok_log, fin_log, empty_log = [], [], [], []
    for model, mode, cond in jobs:
        print(f"\n=== {model}  {mode}  {cond} ===")
        for qi, q in enumerate(qs, 1):
            qid = q["question_id"]
            run_id = f"{model}|{qid}|{cond}"
            if run_id in done:
                continue
            gold_text = (q.get("gold_evidence_text") or "").strip()
            gold_ids = find_gold_chunks(gold_text, all_chunks, 0.6) if gold_text else []
            ids, sims, context, method, k = [], [], NO_CONTEXT, "none", 0
            if cond.startswith("rag_k"):           # identical retrieval to run_pilot.py (top-k of the same 5)
                kk = int(cond[5:])
                emb = ollama_embed([q["question"]], embed_model)[0]
                res = col.query(query_embeddings=[emb], n_results=5, include=["documents", "distances"])
                ids, docs = res["ids"][0][:kk], res["documents"][0][:kk]
                sims = [round(1 - d, 4) for d in res["distances"][0][:kk]]
                context, method, k = format_passages(docs), "dense", kk
            elif cond == "recite":
                context, method = format_passages([recite(q, cache, rec_path)]), "recitation"
            if method == "dense" and gold_ids:
                hit = [i + 1 for i, c in enumerate(ids) if c in gold_ids]
                gold_in, gold_rank = ("yes" if hit else "no"), (hit[0] if hit else "")
            else:
                gold_in, gold_rank = "n/a", ""
            prompt = PROMPT.format(subject=q.get("subject") or "Mathematics", grade="10",
                                   question=q["question"], context=context)
            thinking, finished, otoks, reason = "", "n/a", None, ""
            try:
                if mode == "think":
                    resp, thinking, fin, lat, ptoks, otoks, reason = chat_think(
                        prompt, args.seed, args.num_ctx, args.num_predict)
                    finished = "yes" if fin else "no"
                else:
                    resp, lat, ptoks, otoks = ollama_chat(BASE, prompt, seed=42, num_ctx=8192)
            except Exception as e:
                resp, lat, ptoks = f"[ERROR] {e}", 0, None
            w.writerow({
                "run_id": run_id, "timestamp": datetime.datetime.now().isoformat(timespec="seconds"),
                "question_id": qid, "question_type": q.get("question_type", ""),
                "evidence_structure": q.get("evidence_structure", ""), "model": model,
                "condition": cond, "retrieval_method": method, "top_k": k,
                "retrieved_chunk_ids": ";".join(ids), "retrieval_scores": ";".join(map(str, sims)),
                "gold_chunk_ids_auto": ";".join(gold_ids), "gold_in_top_k": gold_in, "gold_rank": gold_rank,
                "distractor_eligible": "yes" if is_true(q.get("distractor_eligible")) else "no",
                "context_text": context, "prompt_tokens": ptoks,
                "truncated": "yes" if (ptoks and ptoks >= args.num_ctx) else "no",
                "model_response": resp, "final_answer_extracted": extract_final(resp) if resp else "",
                "correctness_auto": auto_check(q.get("reference_answer", ""), resp) if resp else "auto_incorrect",
                "correctness_manual": "", "sufficient_evidence_used": "", "failure_type_manual": "",
                "latency_s": round(lat, 2), "notes": "",
                "mode": mode, "seed": args.seed if mode == "think" else 42,
                "thinking_text": thinking, "thinking_finished": finished,
                "thinking_tokens_est": len(thinking.split()) if mode == "think" else "",
                "output_tokens": otoks, "done_reason": reason,
            })
            fout.flush()
            if mode == "think":
                lat_log.append(lat); tok_log.append(otoks or 0); fin_log.append(finished == "yes"); empty_log.append(not thinking.strip())
            print(f"[{qi}/{len(qs)}] {qid} {cond:<11} {lat:6.1f}s  tokens={otoks}  "
                  f"{'thinking finished' if finished == 'yes' else ('THINKING CUT OFF' if finished == 'no' else '')}",
                  flush=True)
            if args.probe and qi == 1:
                print(subprocess.run(["ollama", "ps"], capture_output=True, text=True).stdout)
    fout.close()

    if lat_log:
        mean_lat = statistics.mean(lat_log)
        print("\n" + "=" * 60)
        print(f"Thinking calls: {len(lat_log)}   mean {mean_lat:.0f}s   max {max(lat_log):.0f}s")
        print(f"Output tokens: mean {statistics.mean(tok_log):.0f}   max {max(tok_log)}")
        print(f"Thinking finished: {sum(fin_log)}/{len(fin_log)}")
        print(f"Answers with EMPTY thinking: {sum(empty_log)}/{len(empty_log)}")
        if args.probe:
            print(f"Estimated time:  phase 1 = {2 * 210 * mean_lat / 3600:.1f} h,  "
                  f"phase 2 = {(210 * mean_lat + 210 * 12) / 3600:.1f} h (approx.)")
    print(f"\nDONE. Upload {out}" + (" and recitations_seed42.csv" if args.phase in ("2", "all") else "") + ".")


if __name__ == "__main__":
    main()
