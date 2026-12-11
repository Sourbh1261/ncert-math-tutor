# Error categories (as used by the first coder)

Each case is a question that the model answered correctly closed book but wrongly with three retrieved passages (RAG-3), Qwen3-1.7B, no thinking, greedy. Assign ONE code to the wrong RAG-3 answer shown. Read the key, the model's final answer, its response text and, where needed, the retrieved passages. Codes are the first coder's; E6 was never used.

| Code | Meaning |
|---|---|
| E1 | wrong value: arithmetic or reasoning slip in a worked solution |
| E2 | wrong value with no working shown |
| E3 | final line gives only part of a multi-part answer (body may be right) |
| E4 | verdict reversed (yes/no, true/false, classification, MCQ letter) |
| E5 | wrong formula or method |
| E7 | gives up / cannot be determined / unfinished |
| E8 | grading fragile (key or question text problem) |
| E9 | unknown / baseline instability |
| E10 | expression or formula only, no value |
| E11 | content taken from the retrieved passage (copied number or theorem) |

Rules the first coder followed: judge the line starting 'Final answer:' against the key (as in grading); use E3 only when the body is right for all parts and the final line gives only some; use E11 only when a number or statement in the answer is visibly taken from a retrieved passage and is wrong for the question; use E9 only when the closed-book answer in the other greedy run is also wrong or unstable; use E1 when the working is shown and contains the slip; use E2 when there is no working. The 'closed_book_final_answer_same_run' column is the closed-book answer of the same greedy run.

Kappa: `sklearn.metrics.cohen_kappa_score(first, second)` or the `kappa()` function in `agreement.py`, with the first-coder column from the KEY file.