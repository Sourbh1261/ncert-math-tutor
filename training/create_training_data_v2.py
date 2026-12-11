"""
Phase 3 (v2): build training files with WORKED SOLUTIONS.

What changed from v1 (which made every fine-tuned model worse, 24% -> ~8%):
  - Targets now contain the full step-by-step solution from worked_solutions.json
    (written by qwen3:4b, kept only if its final answer matched the Exemplar answer).
    v1 targets were "Method: X ... Final answer: (D)" with no working.
  - The user prompt is imported from common.py, so it is byte-for-byte the prompt
    used in evaluation (v1 had an older copy that was missing part of rule 5).
  - A 4th context variant, "mixed" (oracle + distractor, random order), because the
    evaluation also shows 2-5 passages at once (rag_k3/k5, oracle_plus_distractor).
  - Two control conditions for the ablation:
      plain_sft        no passages, target = solution only        (RA-RFT's "SFT")
      method_nolabels  same passages as ours, target = solution    (RA-RFT's "RA-SFT";
                       tests whether the method labels are what matters)

Every style uses the SAME questions, SAME passages and SAME solution text.
The only thing that differs between styles is the short reasoning header
in front of the solution. That is what makes the comparison fair.

Styles and what the header teaches:
  raft             quotes the relevant passage (RAFT), no relevance judgement
  con              a reading note per passage: topic + relevant yes/no (Chain-of-Note)
  trust_align      one overall judgement: evidence sufficient or not (Trust-Align)
  method_grounded  names the METHOD needed, states which method each passage teaches,
                   accepts/rejects each passage on that basis (ours)
  method_nolabels  no header at all (ablation)
  plain_sft        no header, closed-book only (control)

Run from ncert_pilot/:
    python create_training_data_v2.py                  # include hinted solutions (default)
    python create_training_data_v2.py --exclude-hinted

Needs: worked_solutions.json, exemplar_with_retrievals.json, chroma_db/, common.py,
       create_training_data.py (method tables are imported from it).
"""

import argparse
import json
import os
import random
import re
import shutil

import chromadb

from common import PROMPT, NO_CONTEXT, format_passages, ollama_embed
from create_training_data import (EXERCISE_METHOD, CHAPTER_METHOD,
                                  EXEMPLAR_TO_TEXTBOOK, get_distractor_chapter)

STYLES = ["raft", "con", "trust_align", "method_grounded", "method_nolabels", "plain_sft"]
VARIANTS = ["oracle", "distractor", "mixed", "closed"]


# ── text helpers ──
def clean_latex(text):
    """Turn the teacher's LaTeX into the plain-text maths a small model should write."""
    t = text
    t = re.sub(r"\\text\{([^}]*)\}", r"\1", t)
    t = re.sub(r"\\(?:d|t)?frac\{([^{}]*)\}\{([^{}]*)\}", r"(\1)/(\2)", t)
    t = re.sub(r"\\sqrt\{([^{}]*)\}", r"sqrt(\1)", t)
    repl = {r"\times": "×", r"\div": "÷", r"\cdot": "·", r"\Rightarrow": "=>",
            r"\implies": "=>", r"\rightarrow": "->", r"\to": "->", r"\leq": "<=",
            r"\geq": ">=", r"\neq": "≠", r"\pm": "±", r"\pi": "π", r"\theta": "θ",
            r"\angle": "∠", r"\triangle": "△", r"\circ": "°", r"\quad": " ",
            r"\,": " ", r"\left": "", r"\right": "", r"\boxed": ""}
    for k, v in repl.items():
        t = t.replace(k, v)
    t = t.replace("\\\\", "\n").replace("$$", "").replace("$", "")
    t = re.sub(r"\\([a-zA-Z]+)", r"\1", t)          # any remaining \command -> command
    t = re.sub(r"(?<=\S)[ \t]{2,}(?=\S)", " ", t)  # "$ n $" leftovers -> single spaces
    t = re.sub(r"\( +", "(", t)
    t = re.sub(r" +\)", ")", t)
    t = re.sub(r"[ \t]+\n", "\n", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()


def split_solution(sol):
    """Return (working, final_value) from a teacher solution."""
    sol = clean_latex(sol)
    m = list(re.finditer(r"^.*final answer\s*[:\-]\s*(.+)$", sol, flags=re.I | re.M))
    if not m:
        return sol, ""
    last = m[-1]
    final = last.group(1).strip().strip("*").strip()
    working = sol[:last.start()].rstrip()
    working = re.sub(r"(?i)\**\s*final answer\s*\**\s*$", "", working).rstrip()
    return working, final


def topic(chapter):
    return CHAPTER_METHOD.get(chapter, "a different topic").split(" (")[0]


def quote(text, n=25):
    words = text.split()
    return " ".join(words[:n]) + (" ..." if len(words) > n else "")


# ── style headers ──
def header(style, q, passages):
    """passages: list of dicts {num, role: 'oracle'|'distractor', text, chapter}"""
    method = EXERCISE_METHOD[q["exercise"]]
    if style in ("method_nolabels", "plain_sft"):
        return ""

    if style == "raft":
        good = [p for p in passages if p["role"] == "oracle"]
        if good:
            p = good[0]
            return (f'From [Passage {p["num"]}]: "{quote(p["text"])}"\n'
                    f'I use this passage to solve the question.')
        return ""  # RAFT trains on distractor-only contexts without a relevance step

    if style == "con":
        if not passages:
            return "Note: no passages provided."
        notes = []
        for p in passages:
            rel = "relevant" if p["role"] == "oracle" else "not relevant"
            notes.append(f'Note on [Passage {p["num"]}]: it is about {topic(p["chapter"])}; '
                         f'{rel} to this question.')
        return "\n".join(notes)

    if style == "trust_align":
        if not passages:
            return "Evidence: none provided. Answering from my own knowledge."
        good = [p for p in passages if p["role"] == "oracle"]
        if good:
            nums = ", ".join(f'[Passage {p["num"]}]' for p in good)
            return f"Evidence: sufficient. {nums} supports answering this question."
        return "Evidence: insufficient. The passages do not support this question, so I answer from my own knowledge."

    if style == "method_grounded":
        lines = [f"Method needed: {method}"]
        if not passages:
            lines.append("Evidence check: no passages provided. Applying the method from my own knowledge.")
        for p in passages:
            if p["role"] == "oracle":
                lines.append(f'Evidence check: [Passage {p["num"]}] teaches {method}. '
                             f'This method applies. ✓')
            else:
                wrong = CHAPTER_METHOD.get(p["chapter"], "a different method")
                lines.append(f'Evidence check: [Passage {p["num"]}] teaches {wrong}. '
                             f'This method does not apply to this question. ✗')
        if passages and not any(p["role"] == "oracle" for p in passages):
            lines.append("No passage teaches the needed method, so I apply it from my own knowledge.")
        return "\n".join(lines)

    raise ValueError(style)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exclude-hinted", action="store_true")
    args = ap.parse_args()
    random.seed(42)

    with open("worked_solutions.json", encoding="utf-8") as f:
        sols = json.load(f)
    with open("exemplar_with_retrievals.json", encoding="utf-8") as f:
        questions = json.load(f)

    client = chromadb.PersistentClient(path="chroma_db")
    col = client.get_collection("ncert")
    embed_model = (col.metadata or {}).get("embed_model", "all-minilm")
    everything = col.get(include=["documents", "metadatas"])
    chapter_chunks = {}
    for cid, doc, meta in zip(everything["ids"], everything["documents"], everything["metadatas"]):
        chapter_chunks.setdefault(meta.get("book", ""), []).append(doc)

    # back up v1 files once
    os.makedirs(os.path.join("archive", "train_v1"), exist_ok=True)
    for s in ["raft", "con", "trust_align", "method_grounded", "all_styles"]:
        src, dst = f"train_{s}.jsonl", os.path.join("archive", "train_v1", f"train_{s}.jsonl")
        if os.path.exists(src) and not os.path.exists(dst):
            shutil.move(src, dst)

    out = {s: [] for s in STYLES}
    skipped = {"no_solution": 0, "hinted": 0, "no_method": 0, "no_oracle": 0}
    used = 0

    for q in questions:
        rec = sols.get(q["question_id"])
        if not rec or not rec.get("verified"):
            skipped["no_solution"] += 1
            continue
        if args.exclude_hinted and rec.get("hinted"):
            skipped["hinted"] += 1
            continue
        if q["exercise"] not in EXERCISE_METHOD:
            skipped["no_method"] += 1
            continue

        working, final = split_solution(rec["solution"])
        if not final:
            final = q["answer"]
        target_body = f"{working}\n\nFinal answer: {final}"

        # oracle passage: best retrieved chunk from the right chapter
        label = EXEMPLAR_TO_TEXTBOOK.get(q["chapter"], "")
        retrieved = q.get("retrieved_chunks", [])
        oracle = next((r for r in retrieved if r.get("book") == label), None)
        if oracle is None and label:
            # none of the top-5 came from the right chapter: search inside that chapter only
            emb = ollama_embed([q["question"]], embed_model)[0]
            res = col.query(query_embeddings=[emb], n_results=1,
                            where={"book": label}, include=["documents"])
            if res["documents"] and res["documents"][0]:
                oracle = {"text": res["documents"][0][0], "book": label}
                skipped["oracle_from_chapter_search"] = skipped.get("oracle_from_chapter_search", 0) + 1
        if oracle is None:
            skipped["no_oracle"] += 1
            continue
        dist_ch = get_distractor_chapter(q["chapter"])
        dist_pool = chapter_chunks.get(EXEMPLAR_TO_TEXTBOOK.get(dist_ch, ""), [])
        distractor = random.choice(dist_pool) if dist_pool else None
        used += 1

        for variant in VARIANTS:
            if variant == "oracle":
                ps = [{"role": "oracle", "text": oracle["text"], "chapter": q["chapter"]}]
            elif variant == "distractor":
                if not distractor:
                    continue
                ps = [{"role": "distractor", "text": distractor, "chapter": dist_ch}]
            elif variant == "mixed":
                if not distractor:
                    continue
                ps = [{"role": "oracle", "text": oracle["text"], "chapter": q["chapter"]},
                      {"role": "distractor", "text": distractor, "chapter": dist_ch}]
                random.shuffle(ps)
            else:
                ps = []
            for i, p in enumerate(ps, 1):
                p["num"] = i

            context = format_passages([p["text"] for p in ps]) if ps else NO_CONTEXT
            prompt = PROMPT.format(subject="Mathematics", grade="10",
                                   question=q["question"], context=context)

            for style in STYLES:
                if style == "plain_sft" and variant != "closed":
                    continue
                h = header(style, q, ps)
                response = f"{h}\n\n{target_body}" if h else target_body
                out[style].append({
                    "messages": [{"role": "user", "content": prompt},
                                 {"role": "assistant", "content": response}],
                    "metadata": {"question_id": q["question_id"], "variant": variant,
                                 "style": style, "exercise": q["exercise"],
                                 "method": EXERCISE_METHOD[q["exercise"]],
                                 "chapter": q["chapter"], "hinted": rec.get("hinted", False)},
                })

    for style, exs in out.items():
        with open(f"train_{style}.jsonl", "w", encoding="utf-8") as f:
            for ex in exs:
                f.write(json.dumps(ex, ensure_ascii=False) + "\n")
        print(f"train_{style}.jsonl: {len(exs)} examples")

    print(f"\nQuestions used: {used}   skipped: {skipped}")
    print("Old v1 files moved to archive/train_v1/")

    # show one method_grounded mixed example so it can be eyeballed
    ex = next(e for e in out["method_grounded"] if e["metadata"]["variant"] == "mixed")
    print("\n" + "=" * 70 + "\nSAMPLE (method_grounded, mixed) - assistant target:\n" + "=" * 70)
    print(ex["messages"][1]["content"][:1500])


if __name__ == "__main__":
    main()
