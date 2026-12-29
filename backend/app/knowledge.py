"""Load schemes and their official documents."""

import json
from dataclasses import dataclass, field
from pathlib import Path

from .documents import extract_text, split
from .models import Language, SchemeRecord

BACKEND = Path(__file__).resolve().parent.parent
DEMO_FILE = BACKEND / "app" / "data" / "demo_schemes.json"
OFFICIAL = BACKEND / "data" / "official"


@dataclass
class Entry:
    record: SchemeRecord
    chunks: list[str] = field(default_factory=list)  # pieces of the official document


def load_schemes(path: Path) -> list[SchemeRecord]:
    """Stop at startup if the data is wrong, instead of giving wrong answers later."""
    schemes = [SchemeRecord.model_validate(item) for item in json.loads(path.read_text("utf-8"))]
    if len({scheme.id for scheme in schemes}) != len(schemes):
        raise ValueError("scheme ids must be unique")
    return schemes


def load_entries(official: Path = OFFICIAL) -> list[Entry]:
    """Use official schemes as soon as there are any. Never mix them with demo data."""
    records = load_schemes(official / "schemes.json") if (official / "schemes.json").exists() else []
    if not records:
        return [Entry(record) for record in load_schemes(DEMO_FILE)]
    if any(record.is_demo for record in records):
        raise ValueError("schemes.json must hold official schemes only")
    folder = (official / "documents").resolve()
    entries = []
    for record in records:
        path = (folder / record.document).resolve()
        if not path.is_relative_to(folder):
            raise ValueError(f"{record.id}: the document must be inside {folder}")
        entries.append(Entry(record, split(extract_text(path))))
    return entries


def facts(record: SchemeRecord, language: Language) -> str:
    """The checked facts of one scheme as plain text, for the LLM."""
    def lines(title, items):
        return f"{title}:\n" + "\n".join(f"- {getattr(item, language)}" for item in items)

    return "\n".join([
        f"Name: {getattr(record.name, language)}",
        f"Summary: {getattr(record.summary, language)}",
        lines("Benefits", record.benefits),
        lines("Documents needed", record.documents),
        lines("How to apply", record.application_steps),
        lines("Other conditions", record.other_conditions),
    ])
