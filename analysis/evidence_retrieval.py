"""Gold-chunk recall at top 1/3/5, old index (chroma_db, 727 chunks) and clean index (chroma_db_clean, 721 chunks).
Method = run_revision.py / run_pilot.py: query text = the benchmark question, embedding = Ollama all-minilm (/api/embed), Chroma cosine search,
top 5 once; gold chunks = chunks whose text covers >= 0.6 of the gold_evidence_text words (common.find_gold_chunks); benchmark = V5 experiment file.
Read-only on indexes and benchmark. Needs Ollama running (run CPU-only: CUDA_VISIBLE_DEVICES=-1 ollama serve). Writes evidence_retrieval.json.
Run from ncert_pilot/:  python evidence_retrieval.py"""
import csv, json, chromadb
from common import ollama_embed, find_gold_chunks
BENCH = "benchmark/benchmark_ch1_14_210q_experiment_FINAL_V5.csv"
qs = list(csv.DictReader(open(BENCH, newline="", encoding="utf-8-sig"))); assert len(qs) == 210
out = {}
LOG = {"old": ("results_v2/eval_v2_annotated.csv", "qwen3-ncert-base"), "clean": ("results_v2/eval_rev_clean_index_rag3_annotated.csv", "qwen3-ncert-base")}
for name, path in (("old", "chroma_db"), ("clean", "chroma_db_clean")):
    col = chromadb.PersistentClient(path=path).get_collection("ncert")
    em = (col.metadata or {}).get("embed_model", "all-minilm")
    allc = col.get(include=["documents"]); chunks = list(zip(allc["ids"], allc["documents"]))
    embs = ollama_embed([q["question"] for q in qs], em)
    res = {}
    for q, e in zip(qs, embs):
        r = col.query(query_embeddings=[e], n_results=5, include=["distances"])
        gold = find_gold_chunks((q.get("gold_evidence_text") or "").strip(), chunks, 0.6) if (q.get("gold_evidence_text") or "").strip() else []
        res[q["question_id"]] = {"ids": r["ids"][0], "sims": [round(1 - d, 4) for d in r["distances"][0]], "gold": gold}
    # reproduce the logged top-3 ids and scores
    lp, lm = LOG[name]
    logged = {r["question_id"]: r for r in csv.DictReader(open(lp, newline="", encoding="utf-8-sig")) if r["model"] == lm and r["condition"] == "rag_k3" and (name == "old" or r["seed"] == "42")}
    same_ids = sum(logged[q]["retrieved_chunk_ids"].split(";") == res[q]["ids"][:3] for q in res)
    max_dsim = max(abs(a - b) for q in res for a, b in zip(map(float, logged[q]["retrieval_scores"].split(";")), res[q]["sims"][:3]))
    same_gold = sum(set(filter(None, logged[q]["gold_chunk_ids_auto"].split(";"))) == set(res[q]["gold"]) for q in res)
    st = {"chunks": len(chunks), "embed_model": em, "n_with_gold": sum(1 for v in res.values() if v["gold"]), "n_no_gold": sum(1 for v in res.values() if not v["gold"]),
          "logged_top3_ids_reproduced": same_ids, "logged_gold_sets_reproduced": same_gold, "max_abs_score_diff_top3": max_dsim}
    for k in (1, 3, 5):
        hit = sum(1 for v in res.values() if v["gold"] and set(v["gold"]) & set(v["ids"][:k]))
        st[f"hit@{k}"] = hit
    out[name] = {"stats": st, "per_question": res}
json.dump(out, open("evidence_retrieval.json", "w"))
for n in out: print(n, out[n]["stats"])
