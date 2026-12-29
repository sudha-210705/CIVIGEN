"""Measure retrieval and eligibility. Run from backend/:

    python -m evaluation.evaluate BAAI/bge-m3 intfloat/multilingual-e5-small

The "tune" questions choose the similarity limit; only the "test" questions are reported.
"""

import json
import sys
import time
from pathlib import Path

from app.eligibility import check
from app.knowledge import load_entries
from app.models import Profile
from app.retrieval import Search

HERE = Path(__file__).parent
sys.stdout.reconfigure(encoding="utf-8")


def read(name):
    return json.loads((HERE / name).read_text("utf-8"))


def tune(search, ids, questions):
    """Pick the limit that gets the most tune questions right.

    Right means: a relevant scheme is first, or nothing is found for an unrelated question.
    """
    scored = [(q["relevant"], search.semantic_scores(q["question"])) for q in questions]

    def correct(limit):
        total = 0
        for relevant, scores in scored:
            kept = {i: s for i, s in scores.items() if s >= limit}
            total += (ids[max(kept, key=kept.get)] in relevant) if kept else not relevant
        return total

    limits = [n / 100 for n in range(20, 96)]
    best = max(map(correct, limits))
    good = [limit for limit in limits if correct(limit) == best]
    return good[len(good) // 2]  # the middle is the safest choice


def measure(find, ids, questions):
    recall, reciprocal, rejected = [], [], []
    for q in questions:
        found = [ids[i] for i in find(q["question"])][:5]
        if not q["relevant"]:
            rejected.append(not found)
            continue
        recall.append(len(set(found) & set(q["relevant"])) / len(q["relevant"]))
        first = next((n for n, item in enumerate(found, 1) if item in q["relevant"]), None)
        reciprocal.append(1 / first if first else 0)
    def mean(values):
        return sum(values) / len(values) if values else 0
    return mean(recall), mean(reciprocal), mean(rejected)


def main(models):
    entries = load_entries()
    ids = [entry.record.id for entry in entries]
    questions = read("questions.json")
    test = [q for q in questions if q["split"] == "test"]
    if entries[0].record.is_demo:
        print("NOTE: demo data. These numbers check the method; do not report them as results.\n")

    methods = {"BM25": Search(entries).keyword_ranking}
    for model in models:
        from app.semantic import Embedder

        search = Search(entries, Embedder(model))
        search.min_similarity = tune(search, ids, [q for q in questions if q["split"] == "tune"])
        start = time.perf_counter()
        for q in test:
            search.semantic_ranking(q["question"])
        speed = (time.perf_counter() - start) / len(test) * 1000
        print(f"{model}: similarity limit {search.min_similarity}, {speed:.0f} ms per question")
        name = model.split("/")[-1]
        methods[f"Semantic {name}"] = search.semantic_ranking
        index = {id(entry): i for i, entry in enumerate(entries)}
        methods[f"Hybrid {name}"] = lambda q, s=search: [index[id(e)] for e in s.search(q)]

    print(f"\n{'Method':34}{'Language':10}{'Recall@5':>9}{'MRR':>7}{'Unrelated rejected':>20}")
    for name, find in methods.items():
        for language in ("en", "te"):
            result = measure(find, ids, [q for q in test if q["language"] == language])
            print(f"{name:34}{language:10}{result[0]:9.2f}{result[1]:7.2f}{result[2]:20.2f}")

    rules = {entry.record.id: entry.record.rules for entry in entries}
    cases = read("profiles.json")
    wrong = [
        case for case in cases
        if check(rules[case["scheme"]], Profile(**case["profile"])).status != case["expected"]
    ]
    print(f"\nEligibility: {len(cases) - len(wrong)} of {len(cases)} correct")
    for case in wrong:
        print("  WRONG:", case)


if __name__ == "__main__":
    main(sys.argv[1:])
