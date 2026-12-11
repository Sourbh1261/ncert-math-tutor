# Clean-index check: RAG-3, no thinking, sampled (7,168 tokens), seeds 42, 7, 13 (exploratory)

Labels: `known_all.json`. Old index = `chroma_db` (727 chunks, no root signs, pi as 'p'); new index = `chroma_db_clean` (721 chunks, root signs and pi preserved). Same questions, prompt, model, sampling and seeds; closed book = existing condition C (does not use the index). Strict accuracy, seeds averaged per question.

## Per chapter: RAG-3 minus closed book (points)

| Ch | n | closed book | RAG-3 old index | RAG-3 new index | old minus closed | new minus closed | new minus old |
|---|---|---|---|---|---|---|---|
| 1 | 15 | 82.2 | 77.8 | 71.1 | -4.4 | -11.1 | -6.7 |
| 2 | 15 | 97.8 | 93.3 | 95.6 | -4.4 | -2.2 | +2.2 |
| 3 | 15 | 80.0 | 80.0 | 82.2 | +0.0 | +2.2 | +2.2 |
| 4 | 15 | 88.9 | 77.8 | 80.0 | -11.1 | -8.9 | +2.2 |
| 5 | 15 | 53.3 | 44.4 | 48.9 | -8.9 | -4.4 | +4.4 |
| 6 | 15 | 84.4 | 80.0 | 80.0 | -4.4 | -4.4 | +0.0 |
| 7 | 15 | 75.6 | 60.0 | 66.7 | -15.6 | -8.9 | +6.7 |
| 8 | 15 | 55.6 | 60.0 | 51.1 | +4.4 | -4.4 | -8.9 |
| 9 | 15 | 73.3 | 68.9 | 66.7 | -4.4 | -6.7 | -2.2 |
| 10 | 15 | 84.4 | 77.8 | 73.3 | -6.7 | -11.1 | -4.4 |
| 11 | 15 | 51.1 | 26.7 | 26.7 | -24.4 | -24.4 | +0.0 |
| 12 | 15 | 37.8 | 22.2 | 26.7 | -15.6 | -11.1 | +4.4 |
| 13 | 15 | 17.8 | 11.1 | 13.3 | -6.7 | -4.4 | +2.2 |
| 14 | 15 | 73.3 | 75.6 | 68.9 | +2.2 | -4.4 | -6.7 |
| all | 210 | 68.3 | 61.1 | 60.8 | -7.1 | -7.5 | -0.3 |

Chapters 7 to 12 (root or pi dependent keys, n=90): old minus closed -10.4, new minus closed -11.1, new minus old -0.7.
Chapters 1 to 6 and 13, 14 (n=120): old minus closed -4.7, new minus closed -4.7, new minus old -0.0.

## Paired tests (question = unit, sign-flip 10,000, bootstrap 5,000, seed 12345)

| comparison | estimate | 95% CI | p |
|---|---|---|---|
| RAG-3 old index minus closed book | -7.1 | [-12.1, -2.4] | 0.0054 |
| RAG-3 new index minus closed book | -7.5 | [-12.1, -2.9] | 0.0020 |
| RAG-3 new index minus old index | -0.3 | [-3.7, +3.2] | 0.9253 |
| new minus old, chapters 7-12 only | -0.7 | [-5.9, +4.8] | 0.8947 |
| new minus closed, chapters 7-12 only | -11.1 | [-18.5, -3.7] | 0.0036 |

## Retrieval

* Gold chunk in the top 3 (seed-42 rows; old index uses its own gold-chunk matching on 727 chunks, new on 721): old {'yes': 157, 'no': 48, 'n/a': 5}, new {'yes': 158, 'no': 40, 'n/a': 12}.
* Questions whose three retrieved passages are word-for-word identical in both indexes: 14/210 (chunk boundaries moved because words were added or removed).
* Passages with a root sign or pi in the context text, new index: 87/210 questions; old index: 0/210.