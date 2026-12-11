"""
Robustness experiments (new file; run_think_recite.py is not changed except for an --out option).

  --exp B   Non-thinking qwen3-ncert-base with SAMPLING (temperature 0.6, top_p 0.95, top_k 20, seed 42,
            num_ctx 8192, num_predict 1024). closed_book + rag_k3. -> eval_nothink_temp06_seed42.csv
            Purpose: separates "sampling" from "thinking" (the thinking runs sample at 0.6, the old
            baselines are greedy).
  --exp C   Qwen3-0.6B (Q8_0, same quantisation as the 1.7B base), two models from the SAME weights:
              qwen3-06b-nothink : empty <think></think> template, greedy (temp 0, seed 42, num_predict 1024)
              qwen3-06b-think   : forced "<think>\n" template, temp 0.6 / top_p 0.95 / top_k 20, seed 42,
                                  num_predict 7168
            closed_book + rag_k3 for both. -> eval_qwen3_06b.csv

Same prompt (common.PROMPT), same retrieval and same columns as run_think_recite.py.
Run from ncert_pilot/ in the conda env "rag" with Ollama running. Resumable: finished run_ids are skipped.
Never overwrites: a missing output file is created, an existing one is only appended to (resume).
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

from common import (PROMPT, NO_CONTEXT, OLLAMA_URL, NO_THINK_PREFIXES, format_passages, ollama_embed,
                    find_gold_chunks, extract_final, auto_check)
from run_think_recite import BENCH, BASE, FIELDS, THINK_OPTS, read_csv, is_true

SRC_06B = "qwen3:0.6b-q8_0"
M06_NO, M06_TH = "qwen3-06b-nothink", "qwen3-06b-think"
MF_NO, MF_TH = "Modelfile_qwen3_06b_nothink", "Modelfile_qwen3_06b_think"
SAMPLE_OPTS = {"temperature": 0.6, "top_p": 0.95, "top_k": 20, "min_p": 0.0}

OUT_B = "eval_nothink_temp06_seed42.csv"
OUT_C = "eval_qwen3_06b.csv"


def ensure_06b_models():
    have = subprocess.run(["ollama", "list"], capture_output=True, text=True).stdout
    show = subprocess.run(["ollama", "show", SRC_06B, "--modelfile"], capture_output=True, text=True)
    if show.returncode != 0:
        sys.exit(f"{SRC_06B} is not available locally. Run: ollama pull {SRC_06B}\n{show.stderr}")
    src = [l for l in show.stdout.splitlines() if l.startswith("FROM ")][0]
    common = 'PARAMETER stop "<|im_end|>"\nPARAMETER stop "<|im_start|>"\n'
    specs = [
        (M06_NO, MF_NO, f'''{src}

PARAMETER temperature 0
PARAMETER seed 42
PARAMETER num_ctx 8192
PARAMETER num_predict 1024
{common}
TEMPLATE """<|im_start|>user
{{{{ .Prompt }}}}<|im_end|>
<|im_start|>assistant
<think>

</think>

"""
'''),
        (M06_TH, MF_TH, f'''{src}

PARAMETER temperature 0.6
PARAMETER top_p 0.95
PARAMETER top_k 20
PARAMETER min_p 0
PARAMETER seed 42
PARAMETER num_ctx 8192
PARAMETER num_predict 7168
{common}
TEMPLATE """<|im_start|>user
{{{{ .Prompt }}}}<|im_end|>
<|im_start|>assistant
<think>
"""
'''),
    ]
    for name, mf_path, text in specs:
        if re.search(rf"^{re.escape(name)}(:latest)?\s", have, re.M):
            continue
        if os.path.exists(mf_path):
            sys.exit(f"{mf_path} already exists but {name} is not registered. Stop: not overwriting. Ask the user.")
        open(mf_path, "w", encoding="utf-8").write(text)
        print(f"Registering {name} from {SRC_06B} ...")
        if subprocess.run(["ollama", "create", name, "-f", mf_path]).returncode != 0:
            sys.exit("ollama create failed.")


def post_chat(model, prompt, options, think_off):
    payload = {"model": model, "messages": [{"role": "user", "content": prompt}], "stream": False,
               "options": options}
    if think_off and model.startswith(NO_THINK_PREFIXES):
        payload["think"] = False                       # same as common.ollama_chat
    t0 = time.time()
    r = requests.post(f"{OLLAMA_URL}/api/chat", json=payload, timeout=3600)
    r.raise_for_status()
    return r.json(), time.time() - t0


def chat_nothink(model, prompt, options):
    d, lat = post_chat(model, prompt, options, True)
    text = re.sub(r"<think>.*?</think>", "", d["message"]["content"], flags=re.S).strip()
    return text, "", "n/a", lat, d.get("prompt_eval_count"), d.get("eval_count"), d.get("done_reason", "")


def chat_think(model, prompt, options):
    """Same splitting / 'finished' rule as run_think_recite.chat_think, for any model name."""
    d, lat = post_chat(model, prompt, options, False)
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
    return (answer.strip(), thinking.strip(), "yes" if finished else "no", lat,
            d.get("prompt_eval_count"), d.get("eval_count"), d.get("done_reason", ""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exp", choices=["B", "C"], required=True)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out", default="", help="override the output name (used for smoke tests)")
    ap.add_argument("--db", default="chroma_db")
    ap.add_argument("--collection", default="ncert")
    args = ap.parse_args()

    # jobs: (model, mode label, condition, caller, ollama options)
    greedy = {"temperature": 0.0, "seed": 42, "num_ctx": 8192, "num_predict": 1024}
    if args.exp == "B":
        out = OUT_B
        so = dict(SAMPLE_OPTS, seed=42, num_ctx=8192, num_predict=1024)
        jobs = [(BASE, "nothink_temp06", c, chat_nothink, so) for c in ("closed_book", "rag_k3")]
    else:
        out = OUT_C
        ensure_06b_models()
        to = dict(THINK_OPTS, seed=42, num_ctx=8192, num_predict=7168)
        jobs = ([(M06_NO, "nothink", c, chat_nothink, greedy) for c in ("closed_book", "rag_k3")]
                + [(M06_TH, "think", c, chat_think, to) for c in ("closed_book", "rag_k3")])

    out = args.out or out
    qs = [q for q in read_csv(BENCH) if (q.get("question") or "").strip()]
    if args.limit:
        qs = qs[:args.limit]
    col = chromadb.PersistentClient(path=args.db).get_collection(args.collection)
    embed_model = (col.metadata or {}).get("embed_model", "all-minilm")
    everything = col.get(include=["documents"])
    all_chunks = list(zip(everything["ids"], everything["documents"]))

    done = {r["run_id"] for r in read_csv(out)} if os.path.exists(out) else set()
    print(f"output {out}: {len(done)} rows already done (resume)" if done else f"output {out}: new file")
    new_file = not os.path.exists(out)
    fout = open(out, "a", newline="", encoding="utf-8-sig")
    w = csv.DictWriter(fout, fieldnames=FIELDS)
    if new_file:
        w.writeheader()

    stats = {}
    for model, mode, cond, caller, opts in jobs:
        print(f"\n=== {model}  {mode}  {cond} ===", flush=True)
        for qi, q in enumerate(qs, 1):
            qid = q["question_id"]
            run_id = f"{model}|{qid}|{cond}"
            if run_id in done:
                continue
            gold_text = (q.get("gold_evidence_text") or "").strip()
            gold_ids = find_gold_chunks(gold_text, all_chunks, 0.6) if gold_text else []
            ids, sims, context, method, k = [], [], NO_CONTEXT, "none", 0
            if cond.startswith("rag_k"):               # identical retrieval to run_pilot.py / run_think_recite.py
                kk = int(cond[5:])
                emb = ollama_embed([q["question"]], embed_model)[0]
                res = col.query(query_embeddings=[emb], n_results=5, include=["documents", "distances"])
                ids, docs = res["ids"][0][:kk], res["documents"][0][:kk]
                sims = [round(1 - d, 4) for d in res["distances"][0][:kk]]
                context, method, k = format_passages(docs), "dense", kk
            if method == "dense" and gold_ids:
                hit = [i + 1 for i, c in enumerate(ids) if c in gold_ids]
                gold_in, gold_rank = ("yes" if hit else "no"), (hit[0] if hit else "")
            else:
                gold_in, gold_rank = "n/a", ""
            prompt = PROMPT.format(subject=q.get("subject") or "Mathematics", grade="10",
                                   question=q["question"], context=context)
            thinking, finished, otoks, reason, ptoks = "", "n/a", None, "", None
            try:
                resp, thinking, finished, lat, ptoks, otoks, reason = caller(model, prompt, opts)
            except Exception as e:
                resp, lat = f"[ERROR] {e}", 0
            w.writerow({
                "run_id": run_id, "timestamp": datetime.datetime.now().isoformat(timespec="seconds"),
                "question_id": qid, "question_type": q.get("question_type", ""),
                "evidence_structure": q.get("evidence_structure", ""), "model": model,
                "condition": cond, "retrieval_method": method, "top_k": k,
                "retrieved_chunk_ids": ";".join(ids), "retrieval_scores": ";".join(map(str, sims)),
                "gold_chunk_ids_auto": ";".join(gold_ids), "gold_in_top_k": gold_in, "gold_rank": gold_rank,
                "distractor_eligible": "yes" if is_true(q.get("distractor_eligible")) else "no",
                "context_text": context, "prompt_tokens": ptoks,
                "truncated": "yes" if (ptoks and ptoks >= opts["num_ctx"]) else "no",
                "model_response": resp, "final_answer_extracted": extract_final(resp) if resp else "",
                "correctness_auto": auto_check(q.get("reference_answer", ""), resp) if resp else "auto_incorrect",
                "correctness_manual": "", "sufficient_evidence_used": "", "failure_type_manual": "",
                "latency_s": round(lat, 2), "notes": "",
                "mode": mode, "seed": 42, "thinking_text": thinking, "thinking_finished": finished,
                "thinking_tokens_est": len(thinking.split()) if mode == "think" else "",
                "output_tokens": otoks, "done_reason": reason,
            })
            fout.flush()
            s = stats.setdefault((model, cond), {"lat": [], "tok": [], "unfin": 0, "empty": 0, "err": 0})
            s["lat"].append(lat); s["tok"].append(otoks or 0)
            s["unfin"] += finished == "no"
            s["empty"] += (mode == "think" and not thinking.strip())
            s["err"] += resp.startswith("[ERROR]")
            print(f"[{qi}/{len(qs)}] {qid} {cond:<11} {lat:6.1f}s  tokens={otoks}  "
                  f"{'THINKING CUT OFF' if finished == 'no' else ''}", flush=True)
    fout.close()
    print("\n" + "=" * 60)
    for (m, c), s in stats.items():
        print(f"{m:<26} {c:<12} n={len(s['lat'])}  mean {statistics.mean(s['lat']):.1f}s  tokens mean "
              f"{statistics.mean(s['tok']):.0f}  unfinished {s['unfin']}  empty-thinking {s['empty']}  errors {s['err']}")
    print(f"\nDONE {out}")


if __name__ == "__main__":
    main()
