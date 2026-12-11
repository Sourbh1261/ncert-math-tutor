"""Step 2: run every question under every condition and log everything.

Conditions
  closed_book             no context
  rag_k1 / k3 / k5        top-k chunks from ChromaDB (dense retrieval)
  oracle                  your manually verified gold passage only
  distractor              a plausible-but-unsuitable passage only
  oracle_plus_distractor  gold passage + distractor together (Amiraz-style distraction test)

Example (PowerShell):
  python run_pilot.py --benchmark benchmark.csv --models qwen3:1.7b --limit 3     # smoke test
  python run_pilot.py --benchmark benchmark.csv --models qwen3:1.7b               # full pilot
Re-running resumes: rows already in the results file are skipped.
"""
import argparse
import csv
import datetime
import os
import re

import chromadb

from common import (PROMPT, NO_CONTEXT, format_passages, ollama_embed, ollama_chat,
                    find_gold_chunks, extract_final, auto_check)

CONDITIONS = ["closed_book", "rag_k1", "rag_k3", "rag_k5",
              "oracle", "distractor", "oracle_plus_distractor"]

FIELDS = [
    "run_id", "timestamp", "question_id", "question_type", "evidence_structure", "model",
    "condition", "retrieval_method", "top_k", "retrieved_chunk_ids", "retrieval_scores",
    "gold_chunk_ids_auto", "gold_in_top_k", "gold_rank", "distractor_eligible", "context_text", "prompt_tokens",
    "truncated", "model_response", "final_answer_extracted", "correctness_auto",
    "correctness_manual", "sufficient_evidence_used", "failure_type_manual",
    "latency_s", "notes",
]
# sufficient_evidence_used: fill by hand only for rag_k* rows where
#   correctness_manual == correct AND gold_in_top_k == no
# -> "yes" if the retrieved (non-gold) chunks actually contained enough
#    information to answer correctly (your gold annotation was too narrow),
#    "no" if the model got lucky / used only its own knowledge despite bad context.
# This keeps "gold chunk retrieved" and "sufficient evidence retrieved" separate,
# per the pilot finding on pilot_q02.


def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def is_true(value):
    return str(value or "").strip().lower() in {"true", "yes", "y", "1"}


def chapter_key(row):
    for field in ("chapter_id", "chapter", "chapter_name"):
        value = (row.get(field) or "").strip()
        if value:
            return value
    qid = (row.get("question_id") or "").strip().upper()
    match = re.search(r"CH\d{1,2}", qid)
    return match.group(0) if match else qid


def select_questions(questions, one_per_chapter=False, question_ids=""):
    if question_ids:
        wanted = {x.strip() for x in question_ids.split(",") if x.strip()}
        selected = [q for q in questions if q.get("question_id") in wanted]
        found = {q.get("question_id") for q in selected}
        missing = sorted(wanted - found)
        if missing:
            raise ValueError("Question ID(s) not found: " + ", ".join(missing))
        return selected

    if not one_per_chapter:
        return questions

    # For the 14-question integration test, prefer a distractor-eligible
    # question in each chapter so both distraction conditions are exercised.
    selected = []
    by_chapter = {}
    for q in questions:
        key = chapter_key(q)
        by_chapter.setdefault(key, []).append(q)

    for key, rows in by_chapter.items():
        eligible = [q for q in rows if is_true(q.get("distractor_eligible"))]
        selected.append(eligible[0] if eligible else rows[0])

    return selected


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--benchmark", required=True)
    ap.add_argument("--db", default="chroma_db")
    ap.add_argument("--collection", default="ncert")
    ap.add_argument("--models", default="qwen3:1.7b", help="comma-separated Ollama model names")
    ap.add_argument("--out", default="pilot_results.csv")
    ap.add_argument("--conditions", default=",".join(CONDITIONS))
    ap.add_argument("--limit", type=int, default=0, help="only first N questions")
    ap.add_argument("--one-per-chapter", action="store_true", help="select one question from each chapter")
    ap.add_argument(
        "--oracle-field",
        default="oracle_context",
        help="benchmark column used as oracle context",
    )
    ap.add_argument("--question-ids", default="", help="comma-separated exact question IDs; overrides --one-per-chapter")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--num-ctx", type=int, default=8192)
    ap.add_argument("--gold-threshold", type=float, default=0.6)
    args = ap.parse_args()

    questions = read_csv(args.benchmark)
    if questions and args.oracle_field not in questions[0]:
        raise ValueError(
            f"Oracle field '{args.oracle_field}' is missing from benchmark. "
            f"Available columns: {', '.join(questions[0].keys())}"
        )
    questions = [q for q in questions if (q.get("question") or "").strip()]
    questions = select_questions(
        questions,
        one_per_chapter=args.one_per_chapter,
        question_ids=args.question_ids,
    )
    if args.limit:
        questions = questions[:args.limit]
    if not questions:
        raise ValueError("No benchmark questions selected.")
    models = [m.strip() for m in args.models.split(",") if m.strip()]
    conds = [c.strip() for c in args.conditions.split(",") if c.strip()]

    col = chromadb.PersistentClient(path=args.db).get_collection(args.collection)
    embed_model = (col.metadata or {}).get("embed_model", "all-minilm")
    everything = col.get(include=["documents"])
    all_chunks = list(zip(everything["ids"], everything["documents"]))
    print(f"Index: {len(all_chunks)} chunks, embed model = {embed_model}")
    print(f"Oracle context field = {args.oracle_field}")
    done = set()
    if os.path.exists(args.out):
        done = {r["run_id"] for r in read_csv(args.out)}
    new_file = not os.path.exists(args.out)
    fout = open(args.out, "a", newline="", encoding="utf-8-sig")
    w = csv.DictWriter(fout, fieldnames=FIELDS)
    if new_file:
        w.writeheader()

    for qi, q in enumerate(questions, 1):
        qid = q["question_id"]
        gold_text = (q.get("gold_evidence_text") or "").strip()
        oracle = (q.get(args.oracle_field) or "").strip()

        if conds and (
            "oracle" in conds or "oracle_plus_distractor" in conds
        ) and not oracle:
            raise ValueError(
                f"{qid}: oracle field '{args.oracle_field}' is empty."
            )
        distractor = (q.get("distractor_context") or "").strip()
        distractor_eligible = is_true(q.get("distractor_eligible"))

        gold_ids = find_gold_chunks(gold_text, all_chunks, args.gold_threshold) if gold_text else []
        if gold_text and not gold_ids:
            print(f"  WARNING {qid}: gold text not found in index - check it was copied from the indexed PDF")

        # retrieval is model-independent: do it once per question, take top-5, slice for k=1,3
        emb = ollama_embed([q["question"]], embed_model)[0]
        res = col.query(query_embeddings=[emb], n_results=5,
                        include=["documents", "distances"])
        r_ids, r_docs = res["ids"][0], res["documents"][0]
        r_sims = [round(1 - d, 4) for d in res["distances"][0]]

        for model in models:
            for cond in conds:
                run_id = f"{model}|{qid}|{cond}"
                if run_id in done:
                    continue
                retrieval_method, top_k, ids, sims, context = "none", 0, [], [], NO_CONTEXT
                if cond.startswith("rag_k"):
                    top_k = int(cond[5:])
                    retrieval_method = "dense"
                    ids, sims = r_ids[:top_k], r_sims[:top_k]
                    context = format_passages(r_docs[:top_k])
                elif cond == "oracle":
                    if not oracle:
                        raise ValueError(
                            f"{qid}: oracle field '{args.oracle_field}' is empty."
                        )
                    retrieval_method = "oracle"
                    context = format_passages([oracle])
                elif cond == "distractor":
                    if not distractor_eligible:
                        continue
                    if not distractor:
                        print(f"  WARNING {qid}: distractor_eligible=True but distractor_context is blank")
                        continue
                    retrieval_method = "distractor"
                    context = format_passages([distractor])
                elif cond == "oracle_plus_distractor":
                    if not oracle:
                        raise ValueError(
                            f"{qid}: oracle field '{args.oracle_field}' is empty."
                        )
                    if not distractor:
                        continue

                    retrieval_method = "oracle+distractor"
                    context = format_passages([oracle, distractor])

                if retrieval_method == "dense" and gold_ids:
                    hit_pos = [i + 1 for i, cid in enumerate(ids) if cid in gold_ids]
                    gold_in, gold_rank = (
                        "yes" if hit_pos else "no",
                        hit_pos[0] if hit_pos else "",
                    )
                else:
                    gold_in, gold_rank = "n/a", ""

                prompt = PROMPT.format(
                    subject=q.get("subject") or "Mathematics",
                    grade=q.get("class") or "10",
                    question=q["question"],
                    context=context,
                )
                try:
                    resp, lat, ptoks, _ = ollama_chat(
                        model,
                        prompt,
                        seed=args.seed,
                        num_ctx=args.num_ctx,
                    )
                except Exception as e:  # keep going; log the failure
                    resp, lat, ptoks = f"[ERROR] {e}", 0, None

                w.writerow({
                    "run_id": run_id,
                    "timestamp": datetime.datetime.now().isoformat(timespec="seconds"),
                    "question_id": qid, "question_type": q.get("question_type", ""),
                    "evidence_structure": q.get("evidence_structure", ""), "model": model,
                    "condition": cond, "retrieval_method": retrieval_method, "top_k": top_k,
                    "retrieved_chunk_ids": ";".join(ids),
                    "retrieval_scores": ";".join(map(str, sims)),
                    "gold_chunk_ids_auto": ";".join(gold_ids), "gold_in_top_k": gold_in,
                    "gold_rank": gold_rank, "distractor_eligible": "yes" if distractor_eligible else "no",
                    "context_text": context, "prompt_tokens": ptoks,
                    "truncated": "yes" if (ptoks and ptoks >= args.num_ctx) else "no",
                    "model_response": resp, "final_answer_extracted": extract_final(resp),
                    "correctness_auto": auto_check(q.get("reference_answer", ""), resp),
                    "correctness_manual": "", "sufficient_evidence_used": "",
                    "failure_type_manual": "",
                    "latency_s": round(lat, 2),
                    "notes": "",
                })
                fout.flush()
                print(f"[{qi}/{len(questions)}] {model} {qid} {cond:<22} {lat:5.1f}s")
    fout.close()
    print(f"Done -> {args.out}. Now fill correctness_manual (correct / partial / incorrect).")


if __name__ == "__main__":
    main()
