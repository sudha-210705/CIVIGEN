# API contract

**Version 0.1 (draft).** Person A and Person B must both agree before this file changes.

- Base URL in development: `http://localhost:8000`
- JSON, UTF-8. Interactive docs: `http://localhost:8000/docs`
- `language` is `"en"` or `"te"`. All display text comes back in that language.
- The server stores nothing. The frontend keeps the profile and sends it each time.

## Shared objects

### Profile

Every field may be `null` or left out, meaning "not known yet".

| Field | Type |
|---|---|
| `state` | `"TG"` or `"AP"` |
| `age` | whole number, 0 to 120 |
| `occupation` | `farmer`, `student`, `weaver`, `self_employed`, `salaried`, `daily_wage`, `homemaker`, `unemployed`, `retired`, `other` |
| `annual_income` | whole number, yearly family income in rupees, 0 or more |

### Scheme

```json
{
  "id": "demo-tg-farmer",
  "name": "DEMO Farmer Support",
  "state": "TG",
  "summary": "...",
  "benefits": ["..."],
  "documents": ["..."],
  "application_steps": ["..."],
  "other_conditions": ["..."],
  "source": { "title": "Demo data, not an official document", "url": null },
  "is_demo": true
}
```

- `other_conditions`: official conditions the engine cannot check. **Always show these**,
  because an `eligible` result covers only the conditions that were checked.
- `source.url` is `null` for demo data.
- When `is_demo` is `true`, the UI must show a "Demo data" label.

### Eligibility

```json
{
  "status": "need_more_info",
  "reasons": [
    { "field": "state", "passed": true, "text": "State: Telangana required" },
    { "field": "age", "passed": null, "text": "Age: at least 18" }
  ],
  "missing_fields": ["age"]
}
```

| `status` | Meaning |
|---|---|
| `eligible` | Every checked condition passed |
| `not_eligible` | At least one condition failed, even if other details are missing |
| `need_more_info` | Nothing failed, but some details are missing |

`passed` is `true`, `false`, or `null` when the detail is missing.

## Endpoints

### `GET /api/health`

```json
{ "status": "ok", "schemes_loaded": 6 }
```

### `POST /api/chat`

Request (`message`: 1 to 500 characters):

```json
{
  "message": "Is there any help for farmers?",
  "language": "en",
  "profile": { "state": "TG", "age": null, "occupation": "farmer", "annual_income": null }
}
```

Response (`answer` may have several paragraphs, separated by blank lines):

```json
{
  "answer": "I found 1 matching scheme. ...",
  "answer_source": "template",
  "schemes": [ { "...all Scheme fields": "...", "eligibility": { "...": "..." } } ],
  "follow_up": {
    "field": "age",
    "question": "What is your age?",
    "input_type": "number",
    "options": []
  }
}
```

- `schemes` holds at most 5 items: `eligible` first, then `need_more_info`, then `not_eligible`.
  It is empty when nothing matches.
- `answer_source` is `"template"` or `"llm"`.
- `follow_up` is `null` when nothing is missing. For `state` and `occupation`,
  `input_type` is `"choice"` and `options` is a list like `{ "value": "TG", "label": "Telangana" }`.

**Follow-up flow:** save the user's reply in `profile[follow_up.field]`, then send the
**same `message`** again with the updated profile.

### `GET /api/schemes?language=en&state=TG`

`state` is optional. `language` defaults to `en`.

```json
{ "schemes": [ { "...Scheme": "..." } ] }
```

### `GET /api/schemes/{id}?language=en`

Returns one Scheme, or `404`.

### `POST /api/tts`

Request (`text`: 1 to 2000 characters):

```json
{ "text": "...", "language": "te" }
```

Response: audio bytes. Read the type from the `Content-Type` header.
Returns `500` when no speech service answers.

## Errors

Every error has the same shape:

```json
{ "error": { "code": "invalid_request", "message": "profile.age: Input should be less than or equal to 120" } }
```

| HTTP status | `code` |
|---|---|
| 404 | `not_found` |
| 422 | `invalid_request` |
| 500 | `server_error` |
