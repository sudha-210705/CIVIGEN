"""Voice typing accuracy. Run from backend/:

    python -m evaluation.word_error_rate voice.csv

The CSV (UTF-8) has the columns: language, spoken, recognised.
"""

import csv
import re
import sys
import unicodedata


def words(text: str) -> list[str]:
    text = unicodedata.normalize("NFC", text).lower()
    return re.sub(r"[.,!?;:\"'।]", " ", text).split()


def errors(spoken: list[str], recognised: list[str]) -> int:
    """Fewest words to add, remove or change."""
    row = list(range(len(recognised) + 1))
    for i, a in enumerate(spoken, 1):
        previous, row[0] = row[0], i
        for j, b in enumerate(recognised, 1):
            previous, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, previous + (a != b))
    return row[-1]


def main(path: str):
    totals = {}
    with open(path, encoding="utf-8-sig", newline="") as file:
        for line in csv.DictReader(file):
            spoken = words(line["spoken"])
            count = totals.setdefault(line["language"], [0, 0])
            count[0] += errors(spoken, words(line["recognised"]))
            count[1] += len(spoken)
    for language, (wrong, total) in totals.items():
        print(f"{language}: word error rate {wrong / total:.1%} ({wrong} of {total} words)")


if __name__ == "__main__":
    main(sys.argv[1])
