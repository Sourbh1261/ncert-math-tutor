"""
Phase 3 redo, step 1: write worked step-by-step solutions for the 263 Exemplar
training questions using a bigger teacher model (qwen3:4b), and keep only the
solutions whose final answer matches the official Exemplar answer.

Why: the first training data had answer-only targets ("Final answer: (D)"),
which taught the fine-tuned models to skip the working. Accuracy fell from
24% to ~8%.

For each question:
  attempts 1-2: teacher solves on its own (temperature 0, then 0.7)
  attempt 3   : only if all failed, the teacher is told the correct answer and asked
                to derive it (marked hinted=True so we can include or exclude these)
A solution is kept only if its final answer matches the Exemplar answer.

Output: worked_solutions.json   (resumable: re-run to continue where it stopped)
        worked_solutions_review.csv  (questions with no verified solution)

Usage (from ncert_pilot/, Ollama running):
    python generate_solutions.py
    python generate_solutions.py --limit 5        # quick test first
"""

import argparse
import csv
import json
import os
import re

from common import ollama_chat

TEACHER = "qwen3:4b"
IN_PATH = "exemplar_all_questions.json"
OUT_PATH = "worked_solutions.json"
REVIEW_PATH = "worked_solutions_review.csv"

SOLVE_PROMPT = """Solve this NCERT Class 10 Mathematics question step by step, the way a good teacher writes a model solution.

Rules:
- Show every calculation step clearly and briefly. No long explanations.
- Use plain text maths (e.g. x^2, sqrt(2), 3/4).
- {final_rule}

Question:
{question}

Solution:"""

HINT_PROMPT = """Solve this NCERT Class 10 Mathematics question step by step, the way a good teacher writes a model solution.
The correct final answer is: {answer}
Write a complete, correct derivation that reaches this answer from the question. Do not mention that the answer was given to you.

Rules:
- Show every calculation step clearly and briefly. No long explanations.
- Use plain text maths (e.g. x^2, sqrt(2), 3/4).
- {final_rule}

Question:
{question}

Solution:"""

FINAL_RULES = {
    "mcq": 'Check each option if needed. End with exactly one line: "Final answer: (X)" where X is the correct option letter.',
    "true_false": 'Justify your reasoning. End with exactly one line starting "Final answer:" that begins with True, False, Yes or No.',
    "conceptual": 'Justify your reasoning. End with exactly one line starting "Final answer:" stating your conclusion in a few words.',
}
DEFAULT_RULE = 'End with exactly one line: "Final answer: <result>" containing only the final result.'

ATTEMPTS = [(0.0, 42), (0.7, 7)]


# ── answer matching ──
def final_line(text):
    m = re.findall(r"final answer\s*[:\-]\s*(.+)", text or "", flags=re.I)
    return m[-1].strip() if m else ""


def numbers(s):
    s = (s or "").replace("−", "-").replace(",", " ")
    return set(re.findall(r"-?\d+(?:\.\d+)?(?:/\d+)?", s))


def letter(s):
    m = re.search(r"\(?\b([A-Da-d])\b\)?", s or "")
    return m.group(1).upper() if m else None


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


POLARITY = {"yes": "pos", "true": "pos", "no": "neg", "false": "neg"}


def matches(qtype, ref, response):
    got = final_line(response)
    if not got:
        return False
    if qtype == "mcq":
        return letter(ref) is not None and letter(got) == letter(ref)
    ref_n, got_n = norm(ref), norm(got)
    first_ref = ref_n.split()[0] if ref_n else ""
    if first_ref in POLARITY:                      # Yes/No/True/False answers
        first_got = next((w for w in got_n.split() if w in POLARITY), None)
        return first_got is not None and POLARITY[first_got] == POLARITY[first_ref]
    ref_nums = numbers(ref)
    if ref_nums:                                   # numerical answers
        return ref_nums <= numbers(got)
    # word answers, e.g. "Terminating" must not match "non-terminating"
    if ref_n and ref_n in got_n:
        return not ("non " + ref_n in got_n or "not " + ref_n in got_n)
    return False


def strip_think(text):
    """qwen3:4b in Ollama is a thinking model: it reasons first, then writes the
    clean solution after </think> (often with no opening <think> tag).
    Keep only the clean solution."""
    text = text or ""
    if "</think>" in text:
        text = text.split("</think>")[-1]
    return text.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--teacher", default=TEACHER)
    args = ap.parse_args()

    with open(IN_PATH, encoding="utf-8") as f:
        questions = [q for q in json.load(f)
                     if q.get("answer") and len(q.get("question", "")) > 15]
    if args.limit:
        questions = questions[:args.limit]

    done = {}
    if os.path.exists(OUT_PATH):
        with open(OUT_PATH, encoding="utf-8") as f:
            done = json.load(f)
    print(f"{len(questions)} questions, {len(done)} already processed")

    for i, q in enumerate(questions, 1):
        qid = q["question_id"]
        if qid in done:
            continue
        rule = FINAL_RULES.get(q["type"], DEFAULT_RULE)
        record = {"question_id": qid, "type": q["type"], "answer": q["answer"],
                  "solution": None, "verified": False, "hinted": False, "attempts": 0}

        prompts = [(SOLVE_PROMPT.format(question=q["question"], final_rule=rule), t, s, False)
                   for t, s in ATTEMPTS]
        prompts.append((HINT_PROMPT.format(question=q["question"], answer=q["answer"],
                                           final_rule=rule), 0.0, 42, True))

        last = ""
        for prompt, temp, seed, hinted in prompts:
            text, lat, _, _ = ollama_chat(args.teacher, prompt, temperature=temp, seed=seed,
                                          num_ctx=8192, num_predict=6144)
            record["attempts"] += 1
            last = text
            if "</think>" not in text:   # ran out of tokens while still reasoning
                continue
            text = strip_think(text)
            if matches(q["type"], q["answer"], text):
                record.update(solution=text, verified=True, hinted=hinted)
                break
        if not record["verified"]:
            record["last_attempt"] = last

        done[qid] = record
        with open(OUT_PATH, "w", encoding="utf-8") as f:
            json.dump(done, f, indent=2, ensure_ascii=False)

        tag = ("OK" if record["verified"] and not record["hinted"]
               else "OK(hint)" if record["verified"] else "FAIL")
        print(f"[{i}/{len(questions)}] {qid} {q['type']:<18} {tag:<8} attempts={record['attempts']}")

    # ── summary + review file ──
    recs = [done[q["question_id"]] for q in questions if q["question_id"] in done]
    ok = sum(r["verified"] and not r["hinted"] for r in recs)
    hint = sum(r["verified"] and r["hinted"] for r in recs)
    fail = [r for r in recs if not r["verified"]]
    print(f"\nVerified without hint: {ok}  |  with hint: {hint}  |  failed: {len(fail)}  (of {len(recs)})")

    with open(REVIEW_PATH, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["question_id", "type", "exemplar_answer", "teacher_final_line", "last_attempt"])
        for r in fail:
            w.writerow([r["question_id"], r["type"], r["answer"],
                        final_line(r.get("last_attempt", "")), r.get("last_attempt", "")])
    print(f"Failed questions written to {REVIEW_PATH} for a quick manual look.")


if __name__ == "__main__":
    main()