"""Check official documents and prepare vectors. Run from backend/: python -m scripts.build_index"""

import os
import sys

from dotenv import load_dotenv

from app.documents import extract_text, problem_with
from app.knowledge import BACKEND, OFFICIAL, load_entries


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    load_dotenv(BACKEND / ".env")
    entries = load_entries()
    problems = 0
    for entry in entries:
        record = entry.record
        if record.is_demo:
            continue
        problem = problem_with(extract_text(OFFICIAL / "documents" / record.document))
        problems += bool(problem)
        print(f"{'PROBLEM' if problem else 'ok':8}{record.id}: {problem or f'{len(entry.chunks)} chunks'}")
    if entries[0].record.is_demo:
        print("No official schemes yet: using demo data. See docs/DATA.md.")

    from app.main import DEFAULT_MODEL, build_search  # also creates the vectors

    model = os.getenv("EMBEDDING_MODEL", DEFAULT_MODEL)
    search = build_search(entries)
    print(f"{len(entries)} schemes. Search: {'hybrid with ' + model if search.embedder else 'keywords only'}")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
