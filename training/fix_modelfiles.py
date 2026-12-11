"""
Re-register all 5 evaluation models in Ollama with ONE identical Modelfile setup.

Why: the first Modelfiles gave each fine-tuned model a different system prompt
(the method-grounded one was told to "check if evidence teaches the method"),
and none of them matched the training format. That makes the comparison unfair.

This version matches training exactly, for every model:
  - no system prompt (training data had none)
  - an empty <think></think> block before the answer (training used
    enable_thinking=False, and Phase 1 used think=False), so the base model
    answers directly instead of reasoning until it hits the token limit
  - identical decoding parameters

Only the GGUF weights differ between models, so any difference in results
comes from fine-tuning alone.

Usage (from ncert_pilot/):
    python fix_modelfiles.py
"""

import os
import subprocess

MODELS = {
    "qwen3-ncert-base": "qwen3_1.7b_base.gguf",
    "qwen3-ncert-method-grounded": "qwen3_1.7b_method_grounded.gguf",
    "qwen3-ncert-raft": "qwen3_1.7b_raft.gguf",
    "qwen3-ncert-con": "qwen3_1.7b_con.gguf",
    "qwen3-ncert-trust-align": "qwen3_1.7b_trust_align.gguf",
}

GGUF_DIR = "gguf_models"

TEMPLATE = '''FROM {gguf}

PARAMETER temperature 0
PARAMETER seed 42
PARAMETER num_ctx 8192
PARAMETER num_predict 1024
PARAMETER stop "<|im_end|>"
PARAMETER stop "<|im_start|>"

TEMPLATE """<|im_start|>user
{{{{ .Prompt }}}}<|im_end|>
<|im_start|>assistant
<think>

</think>

"""
'''


def main():
    for name, gguf_file in MODELS.items():
        gguf = os.path.abspath(os.path.join(GGUF_DIR, gguf_file))
        if not os.path.exists(gguf):
            print(f"MISSING: {gguf} — skipping {name}")
            continue
        mf = f"Modelfile_v2_{name}"
        with open(mf, "w", encoding="utf-8") as f:
            f.write(TEMPLATE.format(gguf=gguf))
        print(f"Wrote {mf}; registering {name} ...")
        subprocess.run(["ollama", "create", name, "-f", mf], check=True)
    print("\nAll models re-registered with identical settings.")


if __name__ == "__main__":
    main()
