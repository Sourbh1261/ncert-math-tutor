"""
Phase 2B: Retrieve evidence chunks for each Exemplar training question.

For every question in exemplar_all_questions.json that has an answer,
query the existing NCERT ChromaDB index and save the top-5 retrieved
chunks with their similarity scores and metadata.

This produces exemplar_with_retrievals.json — the input for Phase 3
(creating training examples in the 4 styles).

Run from your ncert_pilot/ directory:
    python retrieve_training_chunks.py

Requires: Ollama running on port 11435, ChromaDB index already built.
"""

import json
import os
import chromadb
from common import ollama_embed

# ── Config ──
DB_PATH = "chroma_db"
COLLECTION = "ncert"
EXEMPLAR_PATH = "exemplar_all_questions.json"
OUTPUT_PATH = "exemplar_with_retrievals.json"
TOP_K = 5


def main():
    # ── Load questions ──
    with open(EXEMPLAR_PATH, encoding="utf-8") as f:
        all_questions = json.load(f)

    # Filter to only questions with answers (usable for training)
    questions = [q for q in all_questions if q.get("answer") and len(q.get("question", "")) > 15]
    print(f"Loaded {len(all_questions)} total questions, {len(questions)} with answers")

    # ── Connect to ChromaDB ──
    client = chromadb.PersistentClient(path=DB_PATH)
    col = client.get_collection(COLLECTION)
    embed_model = (col.metadata or {}).get("embed_model", "all-minilm")
    print(f"ChromaDB collection '{COLLECTION}': {col.count()} chunks, embed model = {embed_model}")

    # ── Also load all chunks for chapter-based distractor selection ──
    everything = col.get(include=["documents", "metadatas"])
    all_chunk_ids = everything["ids"]
    all_chunk_docs = everything["documents"]
    all_chunk_metas = everything["metadatas"]
    print(f"Loaded {len(all_chunk_ids)} chunks for distractor pool")

    # Build chapter -> chunk mapping from chunk IDs
    # Chunk IDs look like: "ch1_c0001", "ch2_c0042", etc.
    chapter_chunks = {}
    for cid, doc, meta in zip(all_chunk_ids, all_chunk_docs, all_chunk_metas):
        # Extract chapter from chunk ID (e.g., "ch1_c0001" -> "ch1")
        book = meta.get("book", cid.split("_c")[0] if "_c" in cid else cid)
        chapter_chunks.setdefault(book, []).append({
            "chunk_id": cid,
            "text": doc,
            "page_start": meta.get("page_start", 0),
            "page_end": meta.get("page_end", 0),
        })

    print(f"Chapters in index: {sorted(chapter_chunks.keys())}")

    # ── Retrieve for each question ──
    results = []
    batch_size = 20  # embed questions in batches

    for i in range(0, len(questions), batch_size):
        batch = questions[i:i + batch_size]
        q_texts = [q["question"] for q in batch]

        # Embed all questions in this batch
        embeddings = ollama_embed(q_texts, embed_model)

        for j, (q, emb) in enumerate(zip(batch, embeddings)):
            # Query top-K from the full index
            res = col.query(
                query_embeddings=[emb],
                n_results=TOP_K,
                include=["documents", "distances", "metadatas"]
            )

            retrieved = []
            for k in range(len(res["ids"][0])):
                retrieved.append({
                    "chunk_id": res["ids"][0][k],
                    "text": res["documents"][0][k],
                    "similarity": round(1 - res["distances"][0][k], 4),
                    "book": res["metadatas"][0][k].get("book", ""),
                    "page_start": res["metadatas"][0][k].get("page_start", 0),
                    "page_end": res["metadatas"][0][k].get("page_end", 0),
                })

            # Map Exemplar chapter to textbook chapter label for distractor selection
            # The textbook chunk IDs use labels like "ch1", "ch2", etc.
            exemplar_ch = q["chapter"]
            # Build the expected textbook chapter label
            ch_label = f"ch{exemplar_ch}"

            # Get same-chapter chunks that are NOT in the top-K (distractor pool)
            retrieved_ids = set(r["chunk_id"] for r in retrieved)
            same_chapter = [
                c for c in chapter_chunks.get(ch_label, [])
                if c["chunk_id"] not in retrieved_ids
            ]

            entry = {
                # Original question fields
                "question_id": q["question_id"],
                "chapter": q["chapter"],
                "chapter_name": q.get("chapter_name", ""),
                "exercise": q["exercise"],
                "qnum": q["qnum"],
                "type": q["type"],
                "question": q["question"],
                "answer": q["answer"],
                # Retrieval results
                "retrieved_chunks": retrieved,
                "same_chapter_pool_size": len(same_chapter),
                "textbook_chapter_label": ch_label,
            }
            results.append(entry)

            idx = i + j + 1
            top_sim = retrieved[0]["similarity"] if retrieved else 0
            print(f"  [{idx}/{len(questions)}] {q['question_id']} "
                  f"top_sim={top_sim:.3f} same_ch_pool={len(same_chapter)}")

    # ── Save ──
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"\n{'='*60}")
    print(f"Saved {len(results)} questions with retrievals to {OUTPUT_PATH}")

    # Quick stats
    sims = [r["retrieved_chunks"][0]["similarity"] for r in results if r["retrieved_chunks"]]
    avg_sim = sum(sims) / len(sims) if sims else 0
    print(f"Average top-1 similarity: {avg_sim:.3f}")
    print(f"Min top-1 similarity: {min(sims):.3f}")
    print(f"Max top-1 similarity: {max(sims):.3f}")

    # Chapter distribution
    from collections import Counter
    ch_counts = Counter(r["chapter"] for r in results)
    print(f"\nBy chapter:")
    for ch in sorted(ch_counts):
        pool = next((r["same_chapter_pool_size"] for r in results if r["chapter"] == ch), 0)
        print(f"  Ch{ch}: {ch_counts[ch]} questions, ~{pool} distractor chunks available")


if __name__ == "__main__":
    main()
