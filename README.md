# ncert-math-tutor

Code, benchmark and graded outputs for the paper **"Let the Model Think: Reasoning, Retrieval and Fine-Tuning for a Small Offline NCERT Mathematics Tutor"** (Sourbh and Shivdutt Sharma, IIIT Una).

The study asks whether a small model (Qwen3-1.7B, also Qwen3-0.6B and Llama-3.2-3B) that runs on a laptop with a 4 GB GPU solves NCERT Class 10 maths questions better with retrieval of textbook passages, with its thinking mode, or after QLoRA fine-tuning.

## Folders

| Folder | What is in it |
|---|---|
| `benchmark/` | The 210-question benchmark with answer keys, the 84 distractor passages, and the 67-question changed-numbers set. `audit/` has the key checks and the leakage check. |
| `experiments/` | One folder per experiment (E01 to E14). Each has a README, the raw model outputs (`raw/`), the graded outputs (`annotated/`), the labels, logs and the scripts that ran it. |
| `grading/` | The final AI labels (`known_all.json`), the grading and tolerance-rule scripts and their logs. |
| `analysis/` | The scripts that compute the paper's tables and tests (`paper_analyses.py`, `analysis_*.py`), their outputs in `paper_tests_final_labels/`, and the error analysis. `second_coder_materials/` holds the 100-answer sheet that two classmates graded by hand, with its key. |
| `modelfiles/` | Ollama Modelfiles for the base and fine-tuned models. |
| `training/` | The fine-tuning, merge and export scripts. |
| `code/` | The index-building scripts and benchmark checks. |
| `e7_smoke_test/` | The 20-answer check on thinking in fine-tuned models (log and CSV). |

## Benchmark versions

All runs used the V5 file (`benchmark_ch1_14_210q_experiment_FINAL_V5.csv`). V7 is the release version. It relabels four exercise questions as chapter-text questions; the question text is the same.

## How the answers were graded

Only the final line ("Final answer:") of each response is compared with the key. An AI assistant (Claude) graded all model responses. Two classmates then graded a random sample of 100 answers by hand, and the paper reports how their grades compare with the AI's (Section IV-I of the paper).

## What is not included

- Textbook passages. The columns that held them (`context_text`, `oracle_context`, `distractor_context`, `gold_evidence_text` and similar) are blank in this copy. The chunk IDs, page numbers and scores are kept, so the passages can be rebuilt from your own copy of the book.
- The NCERT textbook, its page text, the chunk index and the Chroma database. The textbook is NCERT's. To rebuild the index, download the book from the NCERT website and run `code/build_index.py`.
- Fine-tuning data and model weights. The training data contains textbook passages.
- Older benchmark versions, superseded label files and smoke tests.

## Source of the questions

The questions come from the NCERT Class 10 Mathematics textbook. The answer keys were checked against the official NCERT answers. They are shared here for research use only.

## Hardware

An RTX 3050 laptop GPU with 4 GB of memory, with models run through Ollama.

## License

The code is under the MIT License (see `LICENSE`). The benchmark questions come from the NCERT textbook and are shared for research use only.
