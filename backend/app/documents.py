"""Read official documents (PDF, HTML, text) and cut them into chunks."""

import re
import unicodedata
from pathlib import Path

CHUNK_SIZE = 900  # characters: short enough to stay on one topic
OVERLAP = 150  # keeps a rule readable when it falls on a cut


def extract_text(path: Path) -> str:
    kind = path.suffix.lower()
    if kind == ".pdf":
        from pypdf import PdfReader

        text = "\n\n".join(page.extract_text() or "" for page in PdfReader(path).pages)
    elif kind in (".html", ".htm"):
        from bs4 import BeautifulSoup

        page = BeautifulSoup(path.read_bytes(), "html.parser")
        for tag in page(["script", "style", "nav", "header", "footer", "noscript"]):
            tag.decompose()
        text = page.get_text("\n")
    elif kind == ".txt":
        text = path.read_text("utf-8")
    else:
        raise ValueError(f"{path.name}: use a PDF, HTML or TXT file")
    return clean(text)


def clean(text: str) -> str:
    text = unicodedata.normalize("NFC", text).replace("\x00", "")
    text = re.sub(r"[^\S\n]+", " ", text)
    text = re.sub(r" ?\n ?", "\n", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def problem_with(text: str) -> str | None:
    """Scanned pages have no text, and old Telugu fonts turn into symbols."""
    if len(text) < 200:
        return "very little text found; it may be a scan, so type the text into a .txt file"
    readable = sum(
        c.isspace() or (c.isascii() and c.isprintable()) or "\u0c00" <= c <= "\u0c7f" or c in "₹–—’‘“”•"
        for c in text
    )
    if readable / len(text) < 0.9:
        return "many unreadable symbols; it may use an old Telugu font"
    return None


def split(text: str) -> list[str]:
    """Cut at the end of a paragraph, sentence or word, in that order of preference."""
    chunks, start = [], 0
    while start < len(text):
        end = min(start + CHUNK_SIZE, len(text))
        if end < len(text):
            for mark in ("\n\n", ". ", "\n", " "):
                cut = text.rfind(mark, start + CHUNK_SIZE // 2, end)
                if cut != -1:
                    end = cut + len(mark)
                    break
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end == len(text):
            break
        # Start the next chunk at a word, never inside one.
        space = text.find(" ", end - OVERLAP, end)
        start = space + 1 if space != -1 else end
    return chunks
