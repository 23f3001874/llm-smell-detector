# LLM Smell Detector

A small, model-agnostic rubric + script for judging whether a piece of
writing shows common signs of being AI-generated ("LLM smells") — overused
words, formulaic structure, hedging, lack of specificity, tone artifacts,
meta-commentary, and formatting tells.

I built this because I wanted a reusable, portable way to sanity-check my own
writing for AI-sounding tics, without depending on any single vendor's
"AI detector" product (which are often unreliable and closed-source). The
rubric is just a prompt — it works with any LLM that can follow instructions
and return JSON, so it doesn't rot as models change.

## Files

- [`rubric.md`](rubric.md) — the actual evaluation prompt and its design
  rationale. You can paste the prompt block directly into any chat LLM
  (ChatGPT, Claude, Gemini, a local Ollama model, ...) with an article
  substituted in, and it returns a structured JSON verdict.
- [`detect_llm_smell.py`](detect_llm_smell.py) — a small script that runs the
  same rubric against a text file via any OpenAI-compatible chat completions
  API (OpenAI, OpenRouter, Ollama, LM Studio, Azure OpenAI, ...).

## Usage

```bash
OPENAI_API_KEY=sk-... python detect_llm_smell.py article.txt
```

Point it at a different provider/model by overriding the base URL:

```bash
OPENAI_API_KEY=ollama OPENAI_BASE_URL=http://localhost:11434/v1 \
    OPENAI_MODEL=llama3 python detect_llm_smell.py article.txt
```

## Output

```json
{
  "scores": {
    "lexical_tics": 2,
    "structural_patterns": 1,
    "hedging": 0,
    "specificity_deficit": 2,
    "tone_artifacts": 1,
    "meta_commentary": 0,
    "formatting_tells": 1
  },
  "total_score": 7,
  "verdict": "possibly AI-assisted",
  "evidence": [
    { "category": "lexical_tics", "quote": "delve into", "why": "classic AI stock phrase" }
  ]
}
```

## Why it's model-agnostic

See the "Design notes" section in [`rubric.md`](rubric.md) — the short
version: the rubric carries its own category definitions and JSON schema
inline, so any model just has to follow instructions and pattern-match text,
not rely on some model-specific notion of what "sounds like AI."
