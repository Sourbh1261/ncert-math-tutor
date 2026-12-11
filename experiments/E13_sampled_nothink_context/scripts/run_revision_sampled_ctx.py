"""Follow-up wrapper (new file; run_revision.py is imported, not edited).

Why: the seed-42 no-thinking context rows in eval_rev_context.csv were generated GREEDY (temperature 0, 1,024 tokens),
because run_revision.main() passes sampled=mode.startswith("nothink_sampled") and the context phase uses mode "nothink".
This wrapper runs the SAMPLED no-thinking versions (temperature 0.6, top_p 0.95, top_k 20, num_predict 7,168, the same
settings as condition C) for the two conditions in the analysis plan, so S4 and S5 compare like with like:
    random_irrelevant_3 (standard prompt)   and   rag_k3 with the neutral prompt
Everything else (retrieval, the fixed random chunks, prompts, columns, resume, error handling) is run_revision's own code.

Usage (from ncert_pilot/, env rag, Ollama up):
    python run_revision_sampled_ctx.py --seeds 42 7 13 --out eval_rev_context_sampled_nothink.csv
    python run_revision_sampled_ctx.py --seeds 42 --limit 3 --out eval_rev_smoke_sampled_ctx.csv      (smoke test)
"""
import sys

import run_revision as rr

CONDITIONS = [("random_irrelevant_3", "standard"), ("rag_k3", "neutral")]


def jobs(phase, seeds, include_existing, budgets=None):
    return [("nothink_sampled_7168", cond, s, variant, 7168) for s in seeds for cond, variant in CONDITIONS]


rr.build_jobs = jobs
if "--phase" not in sys.argv:
    sys.argv += ["--phase", "context"]
rr.main()
