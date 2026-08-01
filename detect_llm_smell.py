#!/usr/bin/env python3
"""Run the LLM-smell rubric (see rubric.md) against an article using any
OpenAI-compatible chat completions endpoint (OpenAI, OpenRouter, Ollama,
LM Studio, Azure OpenAI, etc.) — swap the base URL/model to change providers.

Usage:
    OPENAI_API_KEY=sk-... python detect_llm_smell.py article.txt
    OPENAI_API_KEY=sk-... OPENAI_BASE_URL=http://localhost:11434/v1 \
        OPENAI_MODEL=llama3 python detect_llm_smell.py article.txt
"""
import json
import os
import re
import sys
import urllib.request

RUBRIC_PATH = os.path.join(os.path.dirname(__file__), "rubric.md")


def load_prompt_template() -> str:
    text = open(RUBRIC_PATH, encoding="utf-8").read()
    match = re.search(r"```\n(You are a writing-forensics evaluator.*?)\n```", text, re.S)
    if not match:
        raise RuntimeError("Could not find prompt block in rubric.md")
    return match.group(1)


def call_llm(prompt: str, base_url: str, model: str, api_key: str) -> str:
    url = base_url.rstrip("/") + "/chat/completions"
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0,
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    return body["choices"][0]["message"]["content"]


def main() -> None:
    if len(sys.argv) != 2:
        print(f"usage: {sys.argv[0]} <article.txt>", file=sys.stderr)
        sys.exit(1)

    article = open(sys.argv[1], encoding="utf-8").read()
    template = load_prompt_template()
    prompt = template.replace("{{ARTICLE}}", article)

    base_url = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
    model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("error: set OPENAI_API_KEY (or a provider-compatible key)", file=sys.stderr)
        sys.exit(1)

    raw = call_llm(prompt, base_url, model, api_key)
    try:
        result = json.loads(raw)
    except json.JSONDecodeError:
        print("warning: model did not return clean JSON, printing raw output\n", file=sys.stderr)
        print(raw)
        sys.exit(2)

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
