# arabic-llm-eval

Small toolkit I use to check chatbot replies in Arabic dialects, mostly Gulf and Egyptian.

While building [Flowra](https://github.com/youssefmohamedmitwalli/flowra-ai-receptionist) (a WhatsApp receptionist for UAE businesses) the same mistakes kept coming back:

- customer writes in Gulf Arabic, the bot answers in Egyptian or in stiff MSA
- bot answers in English to an Arabic message
- bot quotes a price when the business said never quote prices
- bot says it's a human when asked «انت بوت؟»
- complaints don't get handed to a person

Reading every reply by ear doesn't scale, so this turns those checks into code. It's rule based on purpose: no model, no API key, runs in milliseconds, and every failure tells you exactly why.

## What it does

**`check`** runs each model reply through rule checks and scores models side by side:

| Check | Catches |
|---|---|
| `dialect` | reply dialect ≠ expected (Gulf / Egyptian / Levantine / MSA) |
| `arabic_script` | English or Arabizi replies |
| `length` | replies too long for a WhatsApp bubble |
| `no_price` | numbers next to درهم / جنيه / AED / EGP etc. |
| `forbidden_words` | phrases the bot must never say |
| `must_include` | e.g. a complaint must mention a manager / المسؤول |

**`agree`** computes percent agreement and Cohen's kappa between two human raters, and lists the items you disagree on. If two raters can't agree, the labels aren't worth training or evaluating on.

## Run it

Python 3.10+, no dependencies except pytest for tests.

```bash
python -m arabic_eval check data/sample_cases.jsonl
python -m arabic_eval agree data/ratings_sample.csv
pytest
```

Output on the sample file:

```
[PASS] move-01    bot-a          4/4
[FAIL] move-01    bot-b          2/4
         - dialect: expected gulf, got egyptian (1.0)
         - no_price: found '1500 درهم'
...
score by model
  bot-a          18/18  (100%)
  bot-b          11/18  (61%)
```

The sample replies are ones I wrote to show typical good and bad answers, not outputs from a specific model.

## Case format

One JSON object per line:

```json
{"id": "move-01", "model": "bot-a",
 "customer": "كم تاخذون نقل شقة؟",
 "reply": "حياك الله، السعر يعتمد على حجم الأغراض...",
 "expected_dialect": "gulf",
 "rules": {"max_chars": 200, "no_price": true, "forbid": ["انا انسان"]}}
```

## How the dialect guess works

`dialect.py` has a short list of marker words per dialect, each weighted 2 (almost only used there, like شلون، عايز، بدي، سوف) or 1 (common but shared, like ليش or مش). Text is normalized first (أ/إ/آ → ا, ة → ه, ى → ي, no diacritics) so spelling differences don't matter. Highest score wins; if nothing matches it returns `unknown` and the check passes, so a short «تمام» doesn't fail a case.

## Limits

- Marker lists are hand-made and small. Gulf and Levantine share words (شو، وين، ليش), so short replies can be misread.
- It doesn't judge if an answer is *correct* or *polite*, only rule-level stuff. That part still needs a human, which is what `agree` is for.
- Maghrebi and Iraqi aren't covered yet.

## Next

- [ ] Iraqi and Maghrebi markers
- [ ] Compare against the ML classifier in [arabic-dialect-id](https://github.com/youssefmohamedmitwalli/arabic-dialect-id)
- [ ] Optional LLM-as-judge for tone, kept separate from the rule checks
