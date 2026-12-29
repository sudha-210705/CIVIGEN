import numpy as np
import pytest

from app.knowledge import Entry, load_entries
from app.retrieval import Search, best_chunks, fuse, tokenize

ENTRIES = load_entries()
SEARCH = Search(ENTRIES)


class FakeEmbedder:
    """Two directions: things about old age, and everything else."""

    def _vector(self, text):
        old = any(word in text.lower() for word in ("pension", "grandmother"))
        return np.array([1.0, 0.0] if old else [0.0, 1.0])

    def query(self, text):
        return np.zeros(2) if "cricket" in text else self._vector(text)

    def documents(self, texts):
        return np.stack([self._vector(text) for text in texts])


def ids(query, **options):
    return [entry.record.id for entry in SEARCH.search(query, **options)]


@pytest.mark.parametrize(
    "query, expected",
    [
        ("Is there any help for farmers?", {"demo-tg-farmer", "demo-ap-farmer"}),
        ("college scholarship", {"demo-tg-student", "demo-ap-student"}),
        ("old age pension", {"demo-tg-pension"}),
        ("HANDLOOM", {"demo-ap-weaver"}),
        ("రైతులకు సహాయం", {"demo-tg-farmer", "demo-ap-farmer"}),
        ("నాకు పెన్షన్ కావాలి", {"demo-tg-pension"}),
        ("చేనేత", {"demo-ap-weaver"}),
    ],
)
def test_expected_schemes_come_first(query, expected):
    assert set(ids(query)[: len(expected)]) == expected


def test_state_name_ranks_that_state_first():
    assert ids("farmer Telangana")[0] == "demo-tg-farmer"
    assert ids("farmer Andhra Pradesh")[0] == "demo-ap-farmer"


@pytest.mark.parametrize("query", ["cricket score", "what is the scheme for me", "???", "🙂"])
def test_unrelated_questions_return_nothing(query):
    assert ids(query) == []


def test_limit():
    assert len(ids("money", limit=2)) == 2


def test_telugu_words_stay_whole():
    assert tokenize("రైతులకు సహాయం") == ["రైతులకు", "సహాయం"]


def test_word_found_in_half_of_the_schemes_still_matches():
    # Standard BM25 scores such a word as zero, which would hide the schemes.
    assert len(ids("Telangana")) == 3


def test_semantic_search_finds_meaning_without_shared_words():
    query = "money for my grandmother"
    assert ids("grandmother") == []
    found = Search(ENTRIES, FakeEmbedder(), 0.5).search(query)
    assert "demo-tg-pension" in [entry.record.id for entry in found]


def test_weak_semantic_matches_are_dropped():
    assert Search(ENTRIES, FakeEmbedder(), 0.5).search("cricket score") == []


def test_fusion_prefers_what_both_searches_found():
    assert fuse([1, 2, 3], [4, 2, 5])[0] == 2
    assert fuse([], []) == []


def test_document_text_is_searched_and_best_chunk_is_used():
    chunks = ["About the office.", "Bring the borewell receipt.", "Opening hours.", "Contact desk."]
    entries = [Entry(ENTRIES[0].record, chunks), *ENTRIES[1:]]
    assert Search(entries).search("borewell")[0].record.id == "demo-tg-farmer"
    assert best_chunks(entries[0], "borewell", limit=1) == [chunks[1]]
