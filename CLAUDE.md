# CIVIGEN

Hybrid RAG chatbot that helps citizens of Telangana and Andhra Pradesh find government
welfare schemes, in English and Telugu, by text or voice. College major project, two people.

- **Person A**: `frontend/`. **Person B**: `backend/`.
- Read `docs/TASKS.md` for the current phase, `docs/API.md` for the shared contract and
  `docs/DATA.md` for adding official schemes.

## How it works

1. The user asks a question and shares age, income, occupation and state when asked.
2. BM25 and semantic search find schemes; Reciprocal Rank Fusion merges the two rankings.
3. The rule engine decides eligibility and asks for missing details.
4. The eligibility sentence comes from fixed text. The LLM then explains the schemes using
   only the retrieved text. If its answer has a number that is not in that text, it is dropped.

## Stack

| Part | Choice |
|---|---|
| Frontend | React, Vite, plain JavaScript, Vitest |
| Backend | Python 3.11+, FastAPI, rank-bm25, pytest |
| Embeddings | sentence-transformers; model set in `backend/.env` |
| Vector store | NumPy file in `backend/index/`, created automatically |
| LLM | Gemini free tier (Interactions API); model set in `backend/.env` |
| Voice | Browser speech recognition; Gemini TTS, with gTTS as backup |

## Commands

Backend, run from `backend/`:

| Task | Windows (PowerShell) | macOS |
|---|---|---|
| Create environment | `py -m venv .venv` | `python3.11 -m venv .venv` |
| Install packages | `.venv\Scripts\python -m pip install -r requirements.txt` | `.venv/bin/python -m pip install -r requirements.txt` |
| Run server | `.venv\Scripts\python -m uvicorn app.main:app --reload` | `.venv/bin/python -m uvicorn app.main:app --reload` |
| Run tests | `.venv\Scripts\python -m pytest` | `.venv/bin/python -m pytest` |

Also from `backend/`, with the same Python: `-m scripts.build_index` checks official documents;
`-m evaluation.evaluate BAAI/bge-m3` measures retrieval and eligibility.

Frontend commands, run from `frontend/` on both systems: `npm install`, `npm run dev`, `npm test`.
On Windows run them in PowerShell; Vitest can fail to start from Git Bash.

## Coding rules

- Keep functions small and names clear. Comment only to explain why.
- **The LLM never decides eligibility.** Only `backend/app/eligibility.py` does.
- Do not send the user's profile to the LLM. Do not collect names, Aadhaar or phone numbers.
- Do not log user messages or profiles.
- Read and write files as UTF-8, because the data contains Telugu.
- Every eligibility rule and retrieval change needs a test.

## Working rules

- Use simple, concise English and explain why before writing code.
- Do one phase at a time, then stop and wait for "next".
- Run and test the code after each phase and show the result.
- Ask before installing software on the computer.
- Check current library and model versions before using them.
- Never commit API keys.
- Never invent scheme rules, amounts or links. Use clearly labelled demo data until the
  team provides official documents.
- Person A works only in `frontend/`, Person B only in `backend/`.
- Do not change `docs/API.md` until both people agree.
