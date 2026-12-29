"""CIVIGEN API. The contract is in docs/API.md."""

import logging
import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from starlette.exceptions import HTTPException as StarletteHTTPException

from . import eligibility, texts
from .knowledge import BACKEND, Entry, facts, load_entries
from .llm import Explainer
from .models import (
    ChatRequest, ChatResponse, Health, Language, Scheme, SchemeList,
    SchemeRecord, SchemeResult, State, TtsRequest,
)
from .retrieval import Search, best_chunks
from .speech import speak

log = logging.getLogger("civigen")
STATUS_ORDER = ("eligible", "need_more_info", "not_eligible")
ERROR_CODES = {404: "not_found", 405: "method_not_allowed", 500: "server_error"}


# Lowest similarity that counts as a match. Chosen with evaluation/evaluate.py,
# because every model uses its own part of the 0 to 1 scale.
MIN_SIMILARITY = {"intfloat/multilingual-e5-small": 0.83, "BAAI/bge-m3": 0.5}
DEFAULT_MODEL = "BAAI/bge-m3"


def build_search(entries: list[Entry]) -> Search:
    model = os.getenv("EMBEDDING_MODEL", DEFAULT_MODEL)
    if not model:
        return Search(entries)
    try:
        from .semantic import Embedder

        return Search(entries, Embedder(model), MIN_SIMILARITY.get(model, 0.5))
    except (ImportError, OSError) as error:
        log.warning("Semantic search is off, using keywords only: %s", error)
        return Search(entries)


load_dotenv(BACKEND / ".env")
ENTRIES = load_entries()
SCHEMES = [entry.record for entry in ENTRIES]
SEARCH = build_search(ENTRIES)
EXPLAINER = Explainer()

app = FastAPI(title="CIVIGEN API", version="0.1")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
        ).split(",")
        if origin.strip()
    ],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


def error(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse({"error": {"code": code, "message": message}}, status_code=status)


@app.exception_handler(RequestValidationError)
async def invalid_request(_: Request, exc: RequestValidationError):
    first = exc.errors()[0]
    place = ".".join(str(part) for part in first["loc"][1:])
    return error(422, "invalid_request", f"{place}: {first['msg']}" if place else first["msg"])


@app.exception_handler(StarletteHTTPException)
async def http_error(_: Request, exc: StarletteHTTPException):
    return error(exc.status_code, ERROR_CODES.get(exc.status_code, "http_error"), str(exc.detail))


@app.exception_handler(Exception)
async def server_error(_: Request, __: Exception):
    return error(500, "server_error", "Something went wrong. Please try again.")


def localize(record: SchemeRecord, language: Language) -> dict:
    """Pick one language from the stored scheme."""
    def pick(items):
        return [getattr(item, language) for item in items]

    return {
        "id": record.id,
        "state": record.state,
        "name": getattr(record.name, language),
        "summary": getattr(record.summary, language),
        "benefits": pick(record.benefits),
        "documents": pick(record.documents),
        "application_steps": pick(record.application_steps),
        "other_conditions": pick(record.other_conditions),
        "source": record.source,
        "is_demo": record.is_demo,
    }


def write_answer(results: list[SchemeResult], language: Language) -> str:
    if not results:
        return texts.NO_MATCH[language]
    parts = [texts.FOUND[language].format(count=len(results))]
    for status in STATUS_ORDER:
        names = [result.name for result in results if result.eligibility.status == status]
        if names:
            parts.append(texts.STATUS[status][language].format(names=", ".join(names)))
    return " ".join(parts)


def explain(question: str, entries: list[Entry], language: Language) -> str | None:
    if not entries:
        return None
    sources = "\n\n---\n\n".join(
        "\n\n".join([facts(entry.record, language), *best_chunks(entry, question)])
        for entry in entries[:3]
    )
    return EXPLAINER.explain(question, sources, language)


@app.get("/api/health")
def health() -> Health:
    return Health(status="ok", schemes_loaded=len(SCHEMES))


@app.post("/api/chat")
def chat(request: ChatRequest) -> ChatResponse:
    language = request.language
    found = SEARCH.search(request.message)
    results = [
        SchemeResult(
            **localize(entry.record, language),
            eligibility=eligibility.check(entry.record.rules, request.profile, language),
        )
        for entry in found
    ]
    possible = [
        entry for entry, result in zip(found, results) if result.eligibility.status != "not_eligible"
    ]
    # sort() keeps the search order for schemes with the same status.
    results.sort(key=lambda result: STATUS_ORDER.index(result.eligibility.status))
    # The eligibility sentence always comes from the rules. The LLM only adds an explanation.
    answer = write_answer(results, language)
    explanation = explain(request.message, possible or found, language)
    return ChatResponse(
        answer=f"{answer}\n\n{explanation}" if explanation else answer,
        answer_source="llm" if explanation else "template",
        schemes=results,
        follow_up=eligibility.next_question([r.eligibility for r in results], language),
    )


@app.get("/api/schemes")
def list_schemes(language: Language = "en", state: State | None = None) -> SchemeList:
    return SchemeList(
        schemes=[
            Scheme(**localize(record, language))
            for record in SCHEMES
            if state is None or record.state == state
        ]
    )


@app.get("/api/schemes/{scheme_id}")
def get_scheme(scheme_id: str, language: Language = "en") -> Scheme:
    for record in SCHEMES:
        if record.id == scheme_id:
            return Scheme(**localize(record, language))
    raise HTTPException(404, "Scheme not found")


@app.post("/api/tts")
def text_to_speech(request: TtsRequest) -> Response:
    audio = speak(request.text, request.language)
    if not audio:
        raise HTTPException(500, "Voice output is not available now")
    return Response(audio[0], media_type=audio[1])
