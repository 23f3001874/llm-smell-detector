# LLM Smell Rubric

A model-agnostic evaluation prompt for judging whether a piece of writing shows
common signs of being AI-generated ("LLM smells"). Paste this whole prompt into
any chat LLM, with the article text substituted in place of `{{ARTICLE}}`, and
it will return a structured, reusable verdict.

## The prompt

```
You are a writing-forensics evaluator. You will be shown one ARTICLE. Score it
against seven categories of "LLM smell" — stylistic and structural signatures
common in AI-generated prose. For EACH category, give an integer 0, 1, or 2:

  0 = not present
  1 = present in a mild/occasional way
  2 = pervasive throughout the piece

Categories:

1. lexical_tics — Overused AI-associated words/phrases: "delve", "boast(s)",
   "tapestry", "underscore(s)", "testament to", "leverage", "robust",
   "seamless", "holistic", "navigate the complexities of", "unlock the power
   of", "in today's fast-paced world", "moreover", "furthermore", "it is
   important to note that", "in conclusion".

2. structural_patterns — Formulaic shape: rule-of-three lists, "it's not just
   X, it's Y" constructions, symmetric on-one-hand/on-the-other-hand framing
   used as a crutch rather than genuine tension, restated-thesis conclusions,
   uniform paragraph/sentence length throughout.

3. hedging — Refusal to commit to a specific claim; excessive qualification
   ("some might argue", "it depends", "in many cases") especially on points
   that don't need hedging.

4. specificity_deficit — Absence of concrete numbers, named entities, dates,
   or lived detail; reliance on generic placeholders ("a company", "many
   people", "one study").

5. tone_artifacts — Uniformly polished grammar with no idiosyncrasy, humor, or
   personality; unearned positivity; no clear point of view or risk taken.

6. meta_commentary — Sentences that describe what the text is about to do or
   just did, rather than doing it: "This essay will explore...", "In this
   piece we will discuss...", "To summarize the above points...".

7. formatting_tells — Overuse of em-dashes, title-case section headers,
   unprompted bullet/numbered lists, emoji, or a neat closing "summary" list
   in a context that doesn't call for one.

For each category scored 1 or 2, quote the exact offending phrase(s) from the
ARTICLE as evidence. Do not invent quotes — only cite text that literally
appears in the ARTICLE.

Return ONLY valid JSON in this exact shape, no prose outside the JSON:

{
  "scores": {
    "lexical_tics": 0,
    "structural_patterns": 0,
    "hedging": 0,
    "specificity_deficit": 0,
    "tone_artifacts": 0,
    "meta_commentary": 0,
    "formatting_tells": 0
  },
  "total_score": 0,
  "verdict": "likely human | possibly AI-assisted | likely AI-generated",
  "evidence": [
    { "category": "...", "quote": "...", "why": "..." }
  ]
}

Verdict thresholds: total_score 0-3 -> "likely human", 4-8 -> "possibly
AI-assisted", 9-14 -> "likely AI-generated". total_score is the sum of the
seven category scores (max 14).

ARTICLE:
{{ARTICLE}}
```

## Design notes (why this is model-agnostic)

- The prompt carries its own scoring rubric, category definitions, and output
  schema inline — it does not rely on any model's built-in notion of "AI
  writing," so results are comparable across models/providers.
- Output is constrained to JSON with a fixed schema, so results from different
  LLMs can be parsed and aggregated identically regardless of which model
  produced them.
- Categories are defined by observable textual features (specific words,
  structural shapes, sentence-level patterns) rather than by asking the model
  to introspect on "how AI writes," which keeps the rubric stable as models
  change over time.
- Evidence-quoting requirement forces grounding in the actual text, reducing
  hallucinated justifications and making scores auditable by a human reviewer.
