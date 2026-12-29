# Setup

## 1. Install the tools

| Tool | Needed by | Version |
|---|---|---|
| Git | Both | Any recent version |
| VS Code, Chrome | Both | Latest |
| Python | Person B (Person A only to run the backend) | 3.11 or newer |
| Node.js | Person A (Person B only to run the frontend) | 24 LTS |

### Windows (PowerShell)

```powershell
winget install Git.Git
winget install Python.Python.3.11
winget install OpenJS.NodeJS.LTS
```

Close and reopen the terminal, then check:

```powershell
git --version
py --version
node --version
npm.cmd --version
```

### macOS (Apple Silicon and Intel)

Install Homebrew from <https://brew.sh>, then:

```bash
brew install git python@3.11 node@24
brew link --overwrite node@24
```

Check:

```bash
git --version
python3.11 --version
node --version
uname -m
```

`uname -m` prints `arm64` for Apple Silicon and `x86_64` for Intel. Homebrew uses
`/opt/homebrew` on Apple Silicon and `/usr/local` on Intel; the commands are the same.

**Intel Mac:** current PyTorch has no Intel Mac build. Delete the `sentence-transformers` line
from your own copy of `requirements.txt` (do not commit that) and set `EMBEDDING_MODEL=` in
`.env`. Everything except semantic search works.

## 2. Set your Git name and email (once)

```
git config --global user.name "Your Name"
git config --global user.email "your-github-email"
```

## 3. Get the code

One person creates an empty **private** GitHub repo (no README) and pushes:

```
git add .
git status
git commit -m "Set up project"
git remote add origin <repo-url>
git push -u origin main
```

Check in `git status` that `.env` and `.venv` are not listed. Add the other person under
GitHub **Settings > Collaborators**. They run `git clone <repo-url>`.

## 4. Run the backend

Windows:

```powershell
cd backend
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
Copy-Item .env.example .env
.venv\Scripts\python -m pytest
.venv\Scripts\python -m uvicorn app.main:app --reload
```

macOS:

```bash
cd backend
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
.venv/bin/python -m pytest
.venv/bin/python -m uvicorn app.main:app --reload
```

Open <http://localhost:8000/docs> to try the API.

The first start downloads the search model (about 2.3 GB). To skip it, set `EMBEDDING_MODEL=`
in `backend/.env`; the app then uses keyword search only.

**Gemini key (free):** create one at <https://aistudio.google.com/apikey> and put it in
`backend/.env` as `GEMINI_API_KEY=...`. Restart the backend. Each person uses their own key.
Without a key the app still works, with fixed sentences and the gTTS voice.
Google may use free-tier text to improve its products, so never type personal details.

## 5. Run the frontend

In a second terminal, on both systems:

```
cd frontend
npm install
npm run dev
```

Open <http://localhost:5173> in Chrome. To work without the backend, copy `.env.example` to
`.env` in `frontend/`, set `VITE_USE_MOCKS=true` and restart.

## 6. Daily Git steps

`main` must always work. Never commit to it directly after the first push.

```
git switch main
git pull
git switch -c backend/semantic-search
```

Person A uses `frontend/...` branch names; Person B uses `backend/...`. When done:

```
git add backend
git commit -m "Add semantic search"
git push -u origin backend/semantic-search
```

Open a pull request on GitHub, let the other person look at it, then merge.

- Person A stages only `frontend`, Person B only `backend`. This prevents most conflicts.
- Change shared files (`docs/`, `CLAUDE.md`) in a separate small pull request.
- If `main` moved while you worked: commit, then `git fetch` and `git merge origin/main`.
- If a conflict appears, talk to each other before choosing a side. Do not force-push.
