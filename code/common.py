"""Shared helpers for the NCERT retrieval-utility pilot.

Everything here is model-agnostic and uses only `requests` + the standard library,
so it works with any Ollama version that has /api/chat and /api/embed.
"""
import re
import time
import requests

OLLAMA_URL = "http://localhost:11435"

# Qwen3 models "think" by default (they emit <think>...</think> before answering).
# We switch that off so every model is compared on the same footing.
NO_THINK_PREFIXES = ("qwen3",)


# ----------------------------------------------------------------------------
# Ollama
# ----------------------------------------------------------------------------
def ollama_embed(texts, model, batch=32):
    out = []
    for i in range(0, len(texts), batch):
        r = requests.post(
            f"{OLLAMA_URL}/api/embed",
            json={"model": model, "input": texts[i:i + batch]},
            timeout=600,
        )
        r.raise_for_status()
        out.extend(r.json()["embeddings"])
    return out


def ollama_chat(model, prompt, temperature=0.0, seed=42, num_ctx=8192, num_predict=1024):
    """Returns (text, latency_s, prompt_tokens, output_tokens).

    num_ctx is set explicitly: Ollama's default context window is small and it
    TRUNCATES silently, which would quietly corrupt the k=5 condition.
    We log prompt_tokens so truncation can be detected afterwards.
    """
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "options": {
            "temperature": temperature,
            "seed": seed,
            "num_ctx": num_ctx,
            "num_predict": num_predict,
        },
    }
    if model.startswith(NO_THINK_PREFIXES):
        payload["think"] = False
    t0 = time.time()
    r = requests.post(f"{OLLAMA_URL}/api/chat", json=payload, timeout=900)
    r.raise_for_status()
    data = r.json()
    text = data["message"]["content"]
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()
    return text, time.time() - t0, data.get("prompt_eval_count"), data.get("eval_count")


# ----------------------------------------------------------------------------
# Chunking
# ----------------------------------------------------------------------------
def chunk_words(words_with_pages, size=120, overlap=30):
    """Sliding word window. words_with_pages = [(word, pdf_page), ...]."""
    step = max(1, size - overlap)
    chunks = []
    n = len(words_with_pages)
    for start in range(0, n, step):
        window = words_with_pages[start:start + size]
        if not window:
            break
        chunks.append({
            "text": " ".join(w for w, _ in window),
            "page_start": window[0][1],
            "page_end": window[-1][1],
            "word_start": start,
        })
        if start + size >= n:
            break
    return chunks


# ----------------------------------------------------------------------------
# Gold-evidence matching (heuristic - verify by eye on the pilot)
# ----------------------------------------------------------------------------
def norm_words(s):
    return re.findall(r"\w+", (s or "").lower())


def coverage(gold_text, chunk_text):
    """Fraction of the gold passage's words that appear in the chunk."""
    g = norm_words(gold_text)
    if not g:
        return 0.0
    c = set(norm_words(chunk_text))
    return sum(1 for w in g if w in c) / len(g)


def find_gold_chunks(gold_text, all_chunks, threshold=0.6):
    """all_chunks = [(chunk_id, text), ...]. Returns ids whose text covers the gold passage."""
    if len(norm_words(gold_text)) < 5:
        return []
    return [cid for cid, txt in all_chunks if coverage(gold_text, txt) >= threshold]


# ----------------------------------------------------------------------------
# Prompt (identical across ALL conditions - only {context} changes)
# ----------------------------------------------------------------------------
PROMPT = """You are answering an NCERT {subject} question for a Class {grade} student.

Instructions:
1. Answer the question carefully and show the necessary steps.
2. Use the supplied textbook context when it is available.
3. Do not add unsupported facts.
4. If the supplied context is insufficient, say so, then answer as best you can.
5. End with exactly one line that starts with "Final answer:".
   - If the question asks you to solve, calculate or find a value, that line
     must contain ONLY the final numeric/algebraic result (e.g. "Final answer: x = 2, 3").
   - If the question asks you to define, check, verify, explain or state whether
     something is true, that line must restate your conclusion in one short
     sentence (e.g. "Final answer: Yes, it is a quadratic equation." or
     "Final answer: The pole should be 5 m from gate B and 12 m from gate A.").
   Do not put a bare number, a coefficient value, or a boxed digit on this line
   unless that number IS the actual answer to the question asked.

Question:
{question}

Textbook Context:
{context}

Answer:"""

NO_CONTEXT = "No external textbook context is provided. Answer using your own knowledge."


def format_passages(passages):
    return "\n\n".join(f"[Passage {i}]\n{p.strip()}" for i, p in enumerate(passages, 1))


# ----------------------------------------------------------------------------
# Answer extraction + a WEAK automatic pre-label (you must confirm by hand)
# ----------------------------------------------------------------------------
def extract_final(resp):
    m = re.findall(r"final answer\s*[:\-]\s*(.+)", resp or "", flags=re.I)
    if m:
        return m[-1].strip()
    return (resp or "").strip()[-200:]


def _numbers(s):
    s = (s or "").replace("\u2212", "-")  # unicode minus -> ascii
    return set(re.findall(r"-?\d+(?:\.\d+)?(?:/\d+)?", s))


def auto_check(reference_answer, response):
    """Pre-label only. reference_answer should hold ONLY the final values
    (e.g. 'x = 2 or x = 3'); put working in reference_solution.

    equal number sets       -> auto_correct
    a reference number missing -> auto_incorrect
    all present + extras    -> needs_manual
    no numbers in reference -> needs_manual  (definitions, concepts)
    """
    ref = _numbers(reference_answer)
    if not ref:
        return "needs_manual"
    got = _numbers(extract_final(response))
    if got == ref:
        return "auto_correct"
    if not ref <= got:
        return "auto_incorrect"
    return "needs_manual"
