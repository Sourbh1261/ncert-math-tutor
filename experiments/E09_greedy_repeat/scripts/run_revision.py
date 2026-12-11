"""
Revision experiments requested by the reviewer (untrained Qwen3-1.7B, same 210 questions, same index,
same prompt as every earlier run unless stated). Nothing existing is overwritten: each phase writes its
own new file (eval_rev_<phase>.csv) and resumes where it stopped. See revision_audit.md for the audit of
the first (untested) version, kept as run_revision_original_untested.py.

PHASES (run from ncert_pilot/, conda env rag, Ollama on port 11435)
  python run_revision.py --phase greedy_repeat              -> eval_rev_greedy_repeat.csv
      Repeat of the original greedy baseline (no thinking, temperature 0, seed 42, 1024 tokens; closed_book and
      rag_k3) to measure how reproducible greedy decoding is on this machine.
  python run_revision.py --phase budget  [--seeds 42 7 13]  -> eval_rev_budget.csv
      Equal-output-budget control. No thinking, SAMPLED like thinking (temp 0.6, top_p 0.95, top_k 20),
      closed_book and rag_k3.
        mode nothink_sampled_7168 (condition C): same 7168-token output limit as thinking, seeds as requested
        mode nothink_sampled_1024 (condition B): 1024-token limit, seeds 7 and 13 only (seed 42 already exists in
                                                 eval_nothink_temp06_seed42_annotated.csv; --include-existing reruns it)
      Conditions A (greedy, 1024) and D (thinking, 7168) already exist and are reused.
  python run_revision.py --phase context [--seeds 42]       -> eval_rev_context.csv
      thinking ON : oracle, distractor, oracle_plus_distractor (no-thinking versions already exist)
      both modes  : random_irrelevant (1 chunk) and random_irrelevant_3 (3 chunks), all from OTHER chapters,
                    fixed per question; rag_k3 with a neutral instruction (prompt_variant "neutral")
      Separates "the retriever brings the wrong text" from "any added text distracts the model", and tests
      whether the prompt's "use the supplied context" instruction drives the loss.
  python run_revision.py --phase forcing [--seeds 42]       -> eval_rev_forcing.csv
      Real thinking budgets: thinking is cut at B in {512, 1024, 2048, 3072, 4096, 7168} tokens; if it has not
      finished, "</think>" is appended by the script and the model must answer (<= 1024 answer tokens).
      Closed book. num_ctx is raised to 10240 so prompt + thinking + answer fit without a context shift.
Common options: --limit N (first N questions; smoke runs automatically write to eval_rev_smoke_<phase>.csv),
                --out FILE (must start with eval_rev_), --seeds (default 42).
Thinking settings everywhere: temp 0.6, top_p 0.95, top_k 20, min_p 0, num_ctx 8192, num_predict 7168,
template ends with an opened <think> tag (model qwen3-ncert-base-think). Unfinished thinking = wrong.
Grade each file with grade_new.py exactly as before (question ids are the benchmark's).
"""
import argparse
import csv
import datetime
import hashlib
import os
import random
import re
import sys
import time

import chromadb
import requests

from common import (PROMPT, NO_CONTEXT, OLLAMA_URL, format_passages, ollama_embed, extract_final, auto_check,
                    find_gold_chunks)

BENCH = os.path.join("benchmark", "benchmark_ch1_14_210q_experiment_FINAL_V5.csv")   # all earlier runs used V5
BASE, THINK = "qwen3-ncert-base", "qwen3-ncert-base-think"
SAMPLE = {"temperature": 0.6, "top_p": 0.95, "top_k": 20, "min_p": 0.0}
FORCING_NUM_CTX = 10240        # prompt (<= ~1.2k tokens) + 7168 thinking + 1024 answer must fit

OLD2 = "2. Use the supplied textbook context when it is available."
NEW2 = ("2. The textbook passages below were found by an automatic search and may not be relevant. "
        "Use them only if they help.")
OLD4 = "4. If the supplied context is insufficient, say so, then answer as best you can."
NEW4 = "4. If the passages are not useful, ignore them and solve the question yourself."
assert OLD2 in PROMPT and OLD4 in PROMPT, "common.PROMPT differs from the version this script expects"
PROMPT_NEUTRAL = PROMPT.replace(OLD2, NEW2).replace(OLD4, NEW4)

FIELDS = ["run_id", "timestamp", "question_id", "question_type", "model", "condition", "mode", "seed",
          "prompt_variant", "budget", "forced", "retrieval_method", "top_k", "retrieved_chunk_ids",
          "retrieval_scores", "gold_chunk_ids_auto", "gold_in_top_k", "gold_rank", "context_text", "prompt_tokens",
          "num_ctx", "truncated", "model_response", "final_answer_extracted", "correctness_auto",
          "correctness_manual", "latency_s", "thinking_text", "thinking_finished", "thinking_tokens",
          "output_tokens", "done_reason", "answer_truncated", "ctx_overflow"]
# ctx_overflow     = prompt_tokens + output_tokens > num_ctx, i.e. Ollama may have shifted the window (the original
#                    thinking runs have the same exposure when a long prompt is followed by very long thinking)
# truncated        = the prompt filled the whole context window (as in run_pilot.py)
# answer_truncated = generation stopped because it hit the token limit (done_reason == "length")
# For think_forced: forced = "yes" when the thinking cap was hit and "</think>" was inserted by the script;
# done_reason / answer_truncated refer to the ANSWER part (second call); thinking_tokens counts the first call.


def read_csv(p):
    with open(p, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def post(path, payload):
    r = requests.post(f"{OLLAMA_URL}{path}", json=payload, timeout=3600)
    r.raise_for_status()
    return r.json()


def chat_nothink(prompt, seed, num_predict, sampled, num_ctx=8192):
    # Greedy (sampled=False) is identical to common.ollama_chat: temperature 0, seed, num_ctx 8192, think=false.
    opts = dict(SAMPLE if sampled else {"temperature": 0.0}, seed=seed, num_ctx=num_ctx, num_predict=num_predict)
    t0 = time.time()
    d = post("/api/chat", {"model": BASE, "messages": [{"role": "user", "content": prompt}],
                           "stream": False, "think": False, "options": opts})
    text = re.sub(r"<think>.*?</think>", "", d["message"]["content"], flags=re.S).strip()
    return dict(resp=text, thinking="", finished="n/a", lat=time.time() - t0, ptoks=d.get("prompt_eval_count"),
                otoks=d.get("eval_count"), ttoks="", reason=d.get("done_reason", ""), forced="", ctx=num_ctx)


def chat_think(prompt, seed, num_ctx=8192):
    opts = dict(SAMPLE, seed=seed, num_ctx=num_ctx, num_predict=7168)
    t0 = time.time()
    d = post("/api/chat", {"model": THINK, "messages": [{"role": "user", "content": prompt}],
                           "stream": False, "options": opts})
    content, thinking = d["message"].get("content", "") or "", d["message"].get("thinking", "") or ""
    if thinking:
        answer, closed = content, True
    elif "</think>" in content:
        thinking, answer = content.split("</think>", 1)
        closed = True
    else:
        thinking, answer, closed = content, "", False
    thinking = thinking.replace("<think>", "").strip()
    fin = bool(thinking) and closed and bool(answer.strip())
    return dict(resp=answer.strip(), thinking=thinking, finished="yes" if fin else "no", lat=time.time() - t0,
                ptoks=d.get("prompt_eval_count"), otoks=d.get("eval_count"), ttoks="",
                reason=d.get("done_reason", ""), forced="", ctx=num_ctx)


def think_forced(prompt, seed, budget, num_ctx):
    """Budget forcing in raw mode: think for at most `budget` tokens, then close the thinking block
    (if the model has not) and let it write the answer (at most 1024 tokens).
    num_ctx must be >= prompt + budget + 1024 or Ollama silently shifts the context window."""
    head = f"<|im_start|>user\n{prompt}<|im_end|>\n<|im_start|>assistant\n<think>\n"
    base = dict(SAMPLE, seed=seed, num_ctx=num_ctx)
    t0 = time.time()
    d1 = post("/api/generate", {"model": THINK, "prompt": head, "raw": True, "stream": False,
                                "options": dict(base, num_predict=budget, stop=["</think>", "<|im_end|>"])})
    thinking = d1.get("response", "")
    # done_reason "stop" = the model produced </think> (or <|im_end|>) by itself; "length" = the cap was hit
    natural = d1.get("done_reason") == "stop"
    d2 = post("/api/generate", {"model": THINK, "prompt": head + thinking.rstrip() + "\n</think>\n\n",
                                "raw": True, "stream": False,
                                "options": dict(base, num_predict=1024, stop=["<|im_end|>", "<|im_start|>"])})
    answer = d2.get("response", "").strip()
    return dict(resp=answer, thinking=thinking.strip(), finished="yes" if answer else "no",
                lat=time.time() - t0, ptoks=d1.get("prompt_eval_count"),
                otoks=(d1.get("eval_count") or 0) + (d2.get("eval_count") or 0), ttoks=d1.get("eval_count"),
                reason=d2.get("done_reason", ""), forced="no" if natural else "yes", ctx=num_ctx)


def build_jobs(phase, seeds, include_existing, budgets=None):
    """job = (mode, condition, seed, prompt_variant, budget)"""
    jobs = []
    if phase == "greedy_repeat":
        # repeat of the original greedy baseline (temperature 0, seed 42, 1024 tokens) to measure its noise floor
        for s in seeds:
            jobs += [("nothink_greedy", c, s, "standard", 1024) for c in ("closed_book", "rag_k3")]
    elif phase == "budget":
        for s in seeds:
            for c in ("closed_book", "rag_k3"):
                jobs.append(("nothink_sampled_7168", c, s, "standard", 7168))                    # condition C
            if s != 42 or include_existing:                                                       # condition B
                for c in ("closed_book", "rag_k3"):
                    jobs.append(("nothink_sampled_1024", c, s, "standard", 1024))
    elif phase == "context":
        for s in seeds:
            jobs += [("think", c, s, "standard", 7168) for c in ("oracle", "distractor", "oracle_plus_distractor")]
            for cond in ("random_irrelevant", "random_irrelevant_3"):
                jobs += [(m, cond, s, "standard", 0) for m in ("nothink", "think")]
            jobs += [(m, "rag_k3", s, "neutral", 0) for m in ("nothink", "think")]
    else:
        for s in seeds:
            jobs += [("think_forced", "closed_book", s, "standard", b) for b in (budgets or (512, 1024, 2048, 3072, 4096, 7168))]
    return jobs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", required=True, choices=["greedy_repeat", "budget", "context", "forcing"])
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--seeds", type=int, nargs="+", default=[42])
    ap.add_argument("--include-existing", action="store_true",
                    help="budget phase: also run condition B for seed 42 (already exists elsewhere)")
    ap.add_argument("--budgets", type=int, nargs="+", default=None, help="forcing phase: thinking budgets to run")
    ap.add_argument("--modes", nargs="+", default=None, help="keep only jobs whose mode is in this list")
    ap.add_argument("--conditions", nargs="+", default=None,
                    help="keep only these conditions; use rag_k3_neutral for the neutral-instruction RAG-3 job")
    ap.add_argument("--out", default="")
    ap.add_argument("--db", default="chroma_db")
    ap.add_argument("--collection", default="ncert")
    ap.add_argument("--expect-chunks", type=int, default=727, help="index size check (727 for the original index)")
    args = ap.parse_args()

    out = args.out or (f"eval_rev_smoke_{args.phase}.csv" if args.limit else f"eval_rev_{args.phase}.csv")
    if not os.path.basename(out).startswith("eval_rev_"):
        sys.exit("Output file name must start with eval_rev_ (so no original result can be overwritten).")

    try:
        have = requests.get(f"{OLLAMA_URL}/api/tags", timeout=30).json()
    except Exception as e:
        sys.exit(f"Ollama is not reachable at {OLLAMA_URL}: {e}")
    names = {m["name"].split(":")[0] for m in have.get("models", [])}
    for m in (BASE, THINK):
        if m not in names:
            sys.exit(f"Ollama model {m} not found. It was created by the earlier runs; check `ollama list`.")

    qs = [q for q in read_csv(BENCH) if (q.get("question") or "").strip()]
    assert len(qs) == 210, f"expected 210 benchmark questions, found {len(qs)}"
    if args.limit:
        qs = qs[:args.limit]
    col = chromadb.PersistentClient(path=args.db).get_collection(args.collection)
    embed_model = (col.metadata or {}).get("embed_model", "all-minilm")
    allc = col.get(include=["documents"])
    chunks = list(zip(allc["ids"], allc["documents"]))
    assert len(chunks) == args.expect_chunks, f"expected {args.expect_chunks} chunks in the index, found {len(chunks)}"
    chap = lambda cid: re.search(r"_CH(\d+)_", cid).group(1)

    def retrieve5(text):
        """Same as run_pilot.py: query the top-5 once, callers slice (k=3 -> first three)."""
        emb = ollama_embed([text], embed_model)[0]
        res = col.query(query_embeddings=[emb], n_results=5, include=["documents", "distances"])
        return res["ids"][0], res["documents"][0], [round(1 - d, 4) for d in res["distances"][0]]

    def irrelevant(q, n):
        """n distinct chunks from OTHER chapters, fixed per question (deterministic)."""
        own = re.search(r"_CH(\d+)_", q["question_id"]).group(1)
        pool = [c for c in chunks if chap(c[0]) != own]
        rng = random.Random(int(hashlib.md5(q["question_id"].encode()).hexdigest(), 16))
        return rng.sample(pool, n)

    jobs = build_jobs(args.phase, args.seeds, args.include_existing, args.budgets)
    if args.modes:
        jobs = [j for j in jobs if j[0] in args.modes]
    if args.conditions:
        jobs = [j for j in jobs if (j[1] + "_neutral" if j[3] == "neutral" else j[1]) in args.conditions]
    print(f"phase {args.phase}  seeds {args.seeds}  questions {len(qs)}  jobs {len(jobs)}  -> {out}", flush=True)

    done = set()
    if os.path.exists(out):
        done = {r["run_id"] for r in read_csv(out) if not r["model_response"].startswith("[ERROR]")}
    new = not os.path.exists(out)
    f = open(out, "a", newline="", encoding="utf-8-sig")
    w = csv.DictWriter(f, fieldnames=FIELDS)
    if new:
        w.writeheader()

    for mode, cond, seed, variant, budget in jobs:
        model = BASE if mode.startswith("nothink") else THINK
        label = f"{model}|{mode}|s{seed}|{variant}|b{budget}"
        print(f"\n=== {label} {cond} ===", flush=True)
        for i, q in enumerate(qs, 1):
            run_id = f"{label}|{q['question_id']}|{cond}"
            if run_id in done:
                continue
            eligible = str(q.get("distractor_eligible", "")).strip().lower() in {"true", "yes", "1"}
            if cond in ("distractor", "oracle_plus_distractor") and not eligible:
                continue
            gold_text = (q.get("gold_evidence_text") or "").strip()
            # ORIGINAL matching method (run_pilot.py): chunks whose text covers the gold passage (>= 0.6)
            gold_ids = find_gold_chunks(gold_text, chunks, 0.6) if gold_text else []
            ids, sims, method, k, gold_in, gold_rank = [], [], "none", 0, "n/a", ""
            if cond == "closed_book":
                context = NO_CONTEXT
            elif cond == "rag_k3":
                r_ids, r_docs, r_sims = retrieve5(q["question"])
                ids, sims, context, method, k = r_ids[:3], r_sims[:3], format_passages(r_docs[:3]), "dense", 3
                if gold_ids:
                    hit = [j + 1 for j, c in enumerate(ids) if c in gold_ids]
                    gold_in, gold_rank = ("yes" if hit else "no"), (hit[0] if hit else "")
            elif cond == "oracle":
                context, method = format_passages([q["oracle_context"]]), "oracle"
            elif cond == "distractor":
                context, method = format_passages([q["distractor_context"]]), "distractor"
            elif cond == "oracle_plus_distractor":
                context, method = format_passages([q["oracle_context"], q["distractor_context"]]), "oracle+distractor"
            elif cond in ("random_irrelevant", "random_irrelevant_3"):
                pick = irrelevant(q, 1 if cond == "random_irrelevant" else 3)
                ids, context, method = [c[0] for c in pick], format_passages([c[1] for c in pick]), "random_other_chapter"
                k = len(pick)
            else:
                raise ValueError(cond)
            prompt = (PROMPT_NEUTRAL if variant == "neutral" else PROMPT).format(
                subject=q.get("subject") or "Mathematics", grade="10", question=q["question"], context=context)
            try:
                if mode == "think":
                    o = chat_think(prompt, seed)
                elif mode == "think_forced":
                    o = think_forced(prompt, seed, budget, FORCING_NUM_CTX)
                else:
                    o = chat_nothink(prompt, seed, budget or 1024, sampled=mode.startswith("nothink_sampled"))
            except Exception as e:
                o = dict(resp=f"[ERROR] {e}", thinking="", finished="", lat=0, ptoks=None, otoks=None, ttoks="",
                         reason="error", forced="", ctx="")
            resp = o["resp"]
            w.writerow({
                "run_id": run_id, "timestamp": datetime.datetime.now().isoformat(timespec="seconds"),
                "question_id": q["question_id"], "question_type": q.get("question_type", ""), "model": model,
                "condition": cond, "mode": mode, "seed": seed, "prompt_variant": variant, "budget": budget,
                "forced": o["forced"], "retrieval_method": method, "top_k": k, "retrieved_chunk_ids": ";".join(ids),
                "retrieval_scores": ";".join(map(str, sims)), "gold_chunk_ids_auto": ";".join(gold_ids),
                "gold_in_top_k": gold_in, "gold_rank": gold_rank, "context_text": context,
                "prompt_tokens": o["ptoks"], "num_ctx": o["ctx"],
                "truncated": "yes" if (o["ptoks"] and o["ctx"] and o["ptoks"] >= o["ctx"]) else "no",
                "model_response": resp, "final_answer_extracted": extract_final(resp) if resp else "",
                "correctness_auto": auto_check(q.get("reference_answer", ""), resp) if resp else "auto_incorrect",
                "correctness_manual": "", "latency_s": round(o["lat"], 2), "thinking_text": o["thinking"],
                "thinking_finished": o["finished"], "thinking_tokens": o["ttoks"], "output_tokens": o["otoks"],
                "done_reason": o["reason"], "answer_truncated": "yes" if o["reason"] == "length" else "no",
                "ctx_overflow": "yes" if (o["ptoks"] and o["otoks"] and o["ctx"]
                                          and o["ptoks"] + o["otoks"] > o["ctx"]) else "no",
            })
            f.flush()
            print(f"[{i}/{len(qs)}] {q['question_id'][9:]:<12} {cond:<22} {o['lat']:6.1f}s tok={o['otoks']}"
                  + ("  CUT OFF" if o["finished"] == "no" else "") + ("  forced" if o["forced"] == "yes" else "")
                  + ("  ERROR" if resp.startswith("[ERROR]") else ""), flush=True)
    f.close()
    print(f"\nDONE. Upload {out} for grading.")


if __name__ == "__main__":
    main()
