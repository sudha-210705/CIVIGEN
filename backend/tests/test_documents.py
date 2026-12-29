import json

import pytest

from app.documents import CHUNK_SIZE, clean, extract_text, problem_with, split
from app.knowledge import DEMO_FILE, load_entries


def test_split_keeps_every_word_and_the_size_limit():
    words = [f"word{i}" for i in range(1500)]
    chunks = split(" ".join(words))
    assert all(len(chunk) <= CHUNK_SIZE for chunk in chunks)
    assert {word for chunk in chunks for word in chunk.split()} == set(words)


def test_split_handles_short_empty_and_unbroken_text():
    assert split("") == []
    assert split("short") == ["short"]
    assert "".join(split("x" * 2000)) == "x" * 2000


def test_html_menus_and_scripts_are_removed(tmp_path):
    page = tmp_path / "page.html"
    page.write_text("<nav>Menu</nav><script>bad()</script><p>రైతు   rule</p>", "utf-8")
    assert extract_text(page) == "రైతు rule"


def test_clean_and_problem_reports():
    assert clean("a \n\n\n\n b\tc") == "a\n\nb c"
    assert "scan" in problem_with("few words")
    assert "font" in problem_with("ÁÂÃ" * 200)
    assert problem_with("రైతులకు సహాయం farmers get help. " * 20) is None


@pytest.fixture
def official(tmp_path):
    (tmp_path / "documents").mkdir()
    (tmp_path / "documents" / "rules.txt").write_text("Rule text for a test.", "utf-8")
    scheme = json.loads(DEMO_FILE.read_text("utf-8"))[0]
    scheme |= {
        "is_demo": False, "document": "rules.txt", "verified_by": "Tester",
        "source": {"title": "Test", "url": "https://example.org/rules"},
    }

    def load(**changes):
        (tmp_path / "schemes.json").write_text(json.dumps([scheme | changes]), "utf-8")
        return load_entries(tmp_path)

    return load


def test_official_data_replaces_demo_data(official):
    entries = official()
    assert len(entries) == 1 and entries[0].chunks == ["Rule text for a test."]


@pytest.mark.parametrize(
    "bad",
    [
        {"verified_by": None},
        {"document": None},
        {"source": {"title": "Test", "url": None}},
        {"is_demo": True},
        {"document": "../schemes.json"},
        {"document": "missing.txt"},
    ],
)
def test_unverified_or_broken_official_data_stops_the_server(official, bad):
    with pytest.raises((ValueError, FileNotFoundError)):
        official(**bad)
