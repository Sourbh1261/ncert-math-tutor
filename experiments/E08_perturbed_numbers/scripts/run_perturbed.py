"""
Contamination control: run the number-perturbed NCERT questions (benchmark_perturbed_v1.csv) under the
same four conditions as the main study, with the SAME models, prompt, retrieval index and settings:

  no thinking : qwen3-ncert-base        closed_book, rag_k3   (greedy: temp 0, seed 42, 1024 tokens)
  thinking    : qwen3-ncert-base-think  closed_book, rag_k3   (temp 0.6, top_p 0.95, top_k 20, 7168 tokens)

The originals of these questions were already run (results_v2/eval_v2_annotated.csv and
eval_think_recite_seed42_annotated.csv), so analysis_perturbed.py compares original vs perturbed
on the same questions.

Usage (from ncert_pilot/, conda env rag, Ollama running):
    python make_perturbed_benchmark.py        # once: builds and verifies the question file
    python run_perturbed.py --limit 4         # optional quick check (16 answers, a few minutes)
    python run_perturbed.py                   # full run, seed 42 (about 1 hour)
    python run_perturbed.py --seed 7          # optional: thinking conditions only, second seed
Resumable: finished rows are skipped. Output: eval_perturbed_seed42.csv (new file; nothing is overwritten).
"""
import argparse
import csv
import datetime
import os
import statistics
import subprocess
import sys
import time

import requests
import chromadb

from common import (PROMPT, NO_CONTEXT, OLLAMA_URL, format_passages, ollama_embed, ollama_chat,
                    extract_final, auto_check)

BENCH = os.path.join("benchmark", "benchmark_perturbed_v1.csv")
BASE, THINK = "qwen3-ncert-base", "qwen3-ncert-base-think"
THINK_OPTS = {"temperature": 0.6, "top_p": 0.95, "top_k": 20, "min_p": 0.0}
FIELDS = ["run_id", "timestamp", "question_id", "base_question_id", "question_type", "model", "condition", "mode",
          "seed", "retrieval_method", "top_k", "retrieved_chunk_ids", "retrieval_scores",
          "chunks_shared_with_original", "context_text", "prompt_tokens", "truncated", "model_response",
          "final_answer_extracted", "correctness_auto", "correctness_manual", "latency_s", "thinking_text",
          "thinking_finished", "thinking_tokens_est", "output_tokens", "done_reason"]


def read_csv(p):
    with open(p, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def chat_think(prompt, seed, num_ctx, num_predict):
    """The think model's template ends with an opened <think> tag, so the output is
    'reasoning </think> answer'. No '</think>' = thinking did not finish (counted wrong)."""
    payload = {"model": THINK, "messages": [{"role": "user", "content": prompt}], "stream": False,
               "options": dict(THINK_OPTS, seed=seed, num_ctx=num_ctx, num_predict=num_predict)}
    t0 = time.time()
    r = requests.post(f"{OLLAMA_URL}/api/chat", json=payload, timeout=3600)
    r.raise_for_status()
    d = r.json()
    content = d["message"].get("content", "") or ""
    thinking = d["message"].get("thinking", "") or ""
    if thinking:
        answer, closed = content, True
    elif "</think>" in content:
        thinking, answer = content.split("</think>", 1)
        closed = True
    else:
        thinking, answer, closed = content, "", False
    thinking = thinking.replace("<think>", "")
    finished = bool(thinking.strip()) and closed and bool(answer.strip())
    return (answer.strip(), thinking.strip(), finished, time.time() - t0,
            d.get("prompt_eval_count"), d.get("eval_count"), d.get("done_reason", ""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--num-ctx", type=int, default=8192)
    ap.add_argument("--num-predict", type=int, default=7168)
    ap.add_argument("--db", default="chroma_db")
    ap.add_argument("--collection", default="ncert")
    args = ap.parse_args()

    if not os.path.exists(BENCH):
        sys.exit(f"{BENCH} not found. Run: python make_perturbed_benchmark.py")
    have = subprocess.run(["ollama", "list"], capture_output=True, text=True).stdout
    for m in (BASE, THINK):
        if m not in have:
            sys.exit(f"Ollama model {m} is not registered. It was created by the earlier runs; check `ollama list`.")

    qs = read_csv(BENCH)
    if args.limit:
        qs = qs[:args.limit]
    out = f"eval_perturbed_seed{args.seed}.csv"
    jobs = [(THINK, "think", "closed_book"), (THINK, "think", "rag_k3")]
    if args.seed == 42:      # the no-thinking runs are greedy, so one run is enough
        jobs = [(BASE, "nothink", "closed_book"), (BASE, "nothink", "rag_k3")] + jobs

    col = chromadb.PersistentClient(path=args.db).get_collection(args.collection)
    embed_model = (col.metadata or {}).get("embed_model", "all-minilm")

    def retrieve(text):
        emb = ollama_embed([text], embed_model)[0]
        res = col.query(query_embeddings=[emb], n_results=5, include=["documents", "distances"])
        return res["ids"][0][:3], res["documents"][0][:3], [round(1 - d, 4) for d in res["distances"][0][:3]]

    done = {r["run_id"] for r in read_csv(out)} if os.path.exists(out) else set()
    new_file = not os.path.exists(out)
    fout = open(out, "a", newline="", encoding="utf-8-sig")
    w = csv.DictWriter(fout, fieldnames=FIELDS)
    if new_file:
        w.writeheader()

    lat = {"think": [], "nothink": []}
    unfinished = 0
    for model, mode, cond in jobs:
        label = model if args.seed == 42 else f"{model}-s{args.seed}"
        print(f"\n=== {label}  {mode}  {cond} ===")
        for qi, q in enumerate(qs, 1):
            run_id = f"{label}|{q['question_id']}|{cond}"
            if run_id in done:
                continue
            ids, sims, context, method, k, shared = [], [], NO_CONTEXT, "none", 0, ""
            if cond == "rag_k3":           # same retrieval as run_pilot.py, queried with the perturbed question
                ids, docs, sims = retrieve(q["question"])
                context, method, k = format_passages(docs), "dense", 3
                shared = len(set(ids) & set(retrieve(q["original_question"])[0]))
            prompt = PROMPT.format(subject=q.get("subject") or "Mathematics", grade="10",
                                   question=q["question"], context=context)
            thinking, finished, otoks, reason, ptoks, t = "", "n/a", None, "", None, 0
            try:
                if mode == "think":
                    resp, thinking, fin, t, ptoks, otoks, reason = chat_think(prompt, args.seed, args.num_ctx,
                                                                              args.num_predict)
                    finished = "yes" if fin else "no"
                    unfinished += not fin
                else:
                    resp, t, ptoks, otoks = ollama_chat(BASE, prompt, seed=42, num_ctx=args.num_ctx)
            except Exception as e:
                resp = f"[ERROR] {e}"
            w.writerow({
                "run_id": run_id, "timestamp": datetime.datetime.now().isoformat(timespec="seconds"),
                "question_id": q["question_id"], "base_question_id": q["base_question_id"],
                "question_type": q["question_type"], "model": label, "condition": cond, "mode": mode,
                "seed": args.seed if mode == "think" else 42, "retrieval_method": method, "top_k": k,
                "retrieved_chunk_ids": ";".join(ids), "retrieval_scores": ";".join(map(str, sims)),
                "chunks_shared_with_original": shared, "context_text": context, "prompt_tokens": ptoks,
                "truncated": "yes" if (ptoks and ptoks >= args.num_ctx) else "no",
                "model_response": resp, "final_answer_extracted": extract_final(resp) if resp else "",
                "correctness_auto": auto_check(q["reference_answer"], resp) if resp else "auto_incorrect",
                "correctness_manual": "", "latency_s": round(t, 2), "thinking_text": thinking,
                "thinking_finished": finished,
                "thinking_tokens_est": len(thinking.split()) if mode == "think" else "",
                "output_tokens": otoks, "done_reason": reason,
            })
            fout.flush()
            lat[mode].append(t)
            print(f"[{qi}/{len(qs)}] {q['question_id'][9:]:<14} {cond:<11} {t:6.1f}s  tokens={otoks}"
                  + ("  THINKING CUT OFF" if finished == "no" else ""), flush=True)
    fout.close()
    print("\n" + "=" * 60)
    for m in lat:
        if lat[m]:
            print(f"{m}: {len(lat[m])} answers, mean {statistics.mean(lat[m]):.1f} s")
    print(f"Thinking not finished: {unfinished}")
    print(f"DONE. Upload {out} for grading.")


if __name__ == "__main__":
    main()
