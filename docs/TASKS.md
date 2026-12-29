# Tasks

Finish one phase, show the test result, then wait for "next".

## Phase 0: Setup (both)

- [x] Shared docs, folders, `.gitignore`, `.env.example`
- [ ] Both people read and agree `docs/API.md`
- [ ] Create a GitHub repo, push `main`, add the other person as collaborator
- [ ] Both people finish `docs/SETUP.md`

## Data collection (both, from Phase 1)

Person A: Telangana. Person B: Andhra Pradesh. Target: about 10 schemes each.

- [ ] Save each official document and record its title, web link and download date
- [ ] Write down its exact rules, benefits, documents and steps
- [ ] The other person checks every rule against the official document
- [ ] No demo scheme may remain in the final demo

## Person A: frontend

- [x] **Phase 1**: React app, chat screen, mock responses matching `docs/API.md`
- [x] **Phase 2**: profile form, follow-up questions, scheme cards, "Demo data" label
- [x] **Phase 3**: English/Telugu interface, phone layout, accessibility basics
- [x] **Phase 4**: voice input and playback code
- [ ] **Phase 4 check**: speak English and Telugu into a real microphone in Chrome
- [x] **Phase 5**: connected to the real backend, loading and error states
- [ ] **Phase 6**: usability test with 5 to 10 people, voice test in both languages
- [ ] A fluent Telugu speaker checks `frontend/src/i18n.js`

## Person B: backend

- [x] **Phase 1**: FastAPI, demo data, eligibility engine, BM25 search, tests
- [x] **Phase 2**: semantic search, rank fusion, comparison of two embedding models
- [x] **Phase 3**: PDF, HTML and text reading, cleaning, chunks, index
- [ ] **Phase 3 data**: add official schemes (`docs/DATA.md`)
- [x] **Phase 4**: Gemini answers from retrieved text only, fixed-text backup, text-to-speech
- [ ] **Phase 4 check**: add a Gemini key and read 20 answers in both languages
- [x] **Phase 5**: frontend and backend tested together
- [ ] **Phase 6**: evaluation (below) with official data
- [ ] A fluent Telugu speaker checks `backend/app/texts.py`

## Evaluation (Phase 6)

| Area | Measure |
|---|---|
| Retrieval | Recall@5 and MRR for BM25, semantic and hybrid, in both languages |
| Eligibility | Accuracy on hand-checked citizen profiles, including boundary values |
| Answers | Two people rate correctness and clarity; count unsupported claims |
| Voice | Word error rate for English and Telugu |

Tools: `python -m evaluation.evaluate <model>` and `python -m evaluation.word_error_rate voice.csv`,
run from `backend/`. The current questions fit the demo data only.

Write test questions and expected results before running the system, so the results are fair.

## Phase 7: Report and demo (both)

- [ ] Person A: interface, voice, usability results, screenshots
- [ ] Person B: architecture, retrieval, eligibility, evaluation results
- [ ] Both: limitations, future work, slides, demo practice, backup video
