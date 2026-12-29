import json

from app.knowledge import DEMO_FILE
from evaluation.evaluate import HERE, measure
from evaluation.word_error_rate import errors, words


def test_measures_on_a_known_example():
    questions = [
        {"question": "a", "relevant": ["x", "y"]},
        {"question": "b", "relevant": ["y"]},
        {"question": "c", "relevant": []},
    ]
    answers = {"a": [0], "b": [0, 1], "c": []}
    assert measure(answers.get, ["x", "y"], questions) == (0.75, 0.75, 1.0)


def test_word_errors():
    assert errors(words("రైతులకు సహాయం కావాలి"), words("రైతులకు కావాలి")) == 1
    assert errors(words("I need help."), words("i need help")) == 0
    assert errors([], ["a", "b"]) == 2


def test_evaluation_files_use_real_scheme_ids():
    known = {scheme["id"] for scheme in json.loads(DEMO_FILE.read_text("utf-8"))}
    used = {i for q in json.loads((HERE / "questions.json").read_text("utf-8")) for i in q["relevant"]}
    used |= {case["scheme"] for case in json.loads((HERE / "profiles.json").read_text("utf-8"))}
    assert used <= known
