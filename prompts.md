# Prompts

These are the prompts used to evaluate the models in the paper. They are copied from the code as it ran, with nothing reworded. Fine-tuning used its own prompts to generate and format training data. Those are in `training/` and are not repeated here.

All prompts are Python format strings. `{subject}`, `{grade}`, `{question}` and `{context}` are filled in per question.

## 1. Main prompt

Defined as `PROMPT` in `code/common.py`. Every condition uses this one, and only `{context}` changes. In the paper's conditions that means closed book, retrieved passages, random chunks and recitation. The neutral control (section 2) is the exception.

```
You are answering an NCERT {subject} question for a Class {grade} student.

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

Answer:
```

### What goes in `{context}`

- **Closed book.** The context is this fixed line (`NO_CONTEXT` in `code/common.py`):

```
No external textbook context is provided. Answer using your own knowledge.
```

- **Retrieved or random passages.** Each passage is written as `[Passage i]`, then a new line, then the passage text with surrounding whitespace removed. Passages are separated by a blank line (`format_passages` in `code/common.py`). For example:

```
[Passage 1]
<text of the first passage>

[Passage 2]
<text of the second passage>
```

- **Recitation.** The model's own recitation (section 3) is formatted the same way, as a single `[Passage 1]`.

## 2. Neutral prompt

Used for the neutral-wording check (S1 and S4 in the paper), with three retrieved passages, both with and without thinking. It is the main prompt with item 2 and item 4 replaced. It is built in `experiments/E09` to `E14/scripts/run_revision.py` (`PROMPT_NEUTRAL`), and the replacement text is also quoted in `analysis/run_phase4_analysis.py`.

| Item | Main prompt | Neutral prompt |
|---|---|---|
| 2 | Use the supplied textbook context when it is available. | The textbook passages below were found by an automatic search and may not be relevant. Use them only if they help. |
| 4 | If the supplied context is insufficient, say so, then answer as best you can. | If the passages are not useful, ignore them and solve the question yourself. |

The full text after the replacement:

```
You are answering an NCERT {subject} question for a Class {grade} student.

Instructions:
1. Answer the question carefully and show the necessary steps.
2. The textbook passages below were found by an automatic search and may not be relevant. Use them only if they help.
3. Do not add unsupported facts.
4. If the passages are not useful, ignore them and solve the question yourself.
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

Answer:
```

## 3. Recitation prompt

Used in the recitation check. The base model writes a short passage from memory with thinking off, once per question, and the text is cached. That passage then takes the place of the retrieved passages in the main prompt (section 1). Defined as `RECITE_PROMPT` in `experiments/E06_thinking_recite_rag/scripts/run_think_recite.py`. `experiments/E07` holds an identical copy of the script.

```
You are helping a Class 10 student with NCERT Mathematics.

Write, from your own memory, the part of the NCERT Class 10 Mathematics textbook that a student
needs in order to solve the question below: the relevant definitions, formulas, theorems or
standard method. Write it as a short textbook passage of about 120 words.

Rules:
- Do NOT solve the question.
- Do NOT use the numbers from the question.
- Write only the textbook passage, nothing else.

Question:
{question}

Textbook passage:
```

## Answer grading

Only the line that starts with "Final answer:" is judged. The grading code is in `grading/`.
