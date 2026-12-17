"""Local model access through Ollama (runs on your own machine)."""
import os
import re

import ollama

MODEL = os.getenv("AGENTFORGE_MODEL", "qwen2.5-coder:1.5b")


def ask(system, user, temperature=0.2, model=None):
    messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    options = {"temperature": temperature}
    try:
        reply = ollama.chat(model=model or MODEL, messages=messages, options=options)
    except ollama.ResponseError as error:
        if "CUDA" not in str(error):
            raise
        options["num_gpu"] = 0  # graphics card failed, so use the CPU
        reply = ollama.chat(model=model or MODEL, messages=messages, options=options)
    return reply["message"]["content"]


def extract_code(text):
    match = re.search(r"```(?:python)?\s*\n(.*?)```", text, re.DOTALL)
    return (match.group(1) if match else text).strip()
