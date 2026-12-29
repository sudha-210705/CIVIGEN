# Adding official schemes

The app uses made-up demo schemes until `backend/data/official/schemes.json` exists.
After that it uses **only** official schemes. The two are never mixed.

## For each scheme

1. **Download** the official document (guidelines, government order or web page) from a
   government website. Use a PDF, HTML or TXT file.
2. **Save** it in `backend/data/official/documents/`.
3. **Add** an entry to `backend/data/official/schemes.json`, which is a list `[ ... ]`.
4. **Check:** the other person compares every rule and amount with the document, then puts
   their name in `verified_by`. The server refuses to start without it.
5. **Build:** run `python -m scripts.build_index` from `backend/`. It reports unreadable documents.

If a PDF is a scan or uses an old Telugu font, type its text into a `.txt` file.

## Entry format

Replace every `...` with text from the document. Copy the format, not the values.

```json
{
  "id": "tg-short-name",
  "state": "TG",
  "name": { "en": "...", "te": "..." },
  "summary": { "en": "...", "te": "..." },
  "benefits": [{ "en": "...", "te": "..." }],
  "documents": [{ "en": "...", "te": "..." }],
  "application_steps": [{ "en": "...", "te": "..." }],
  "other_conditions": [{ "en": "...", "te": "..." }],
  "keywords": ["...", "..."],
  "rules": [
    { "field": "state", "op": "in", "value": ["TG"] },
    { "field": "occupation", "op": "in", "value": ["..."] },
    { "field": "age", "op": "min", "value": 0 },
    { "field": "annual_income", "op": "max", "value": 0 }
  ],
  "source": { "title": "...", "url": "https://..." },
  "is_demo": false,
  "document": "file-name.pdf",
  "verified_by": "..."
}
```

## Rules

- `min` and `max` include the number itself: `max 60` accepts 60 and rejects 61.
- Add a rule only when the document states it. Delete the lines that do not apply.
- The engine checks only state, age, occupation and yearly family income. Put **every other
  condition** (gender, caste, land, ration card, other pensions) in `other_conditions`, so
  the user is told to confirm it.
- If income limits differ between villages and cities, do not pick one. Leave the rule out and
  explain both limits in `other_conditions`.
- Occupation values are listed in `docs/API.md`.
- `keywords`: other words people use for the scheme, in both languages, including common
  Telugu word forms.

## After adding schemes

Rewrite `backend/evaluation/questions.json` and `profiles.json` for the official schemes
**before** running the evaluation. Demo results must not go in the report.
