"""Hybrid search: BM25 keywords and semantic vectors, merged by rank."""

import math
import re
import unicodedata

import numpy as np
from rank_bm25 import BM25Okapi

from .knowledge import Entry
from .models import SchemeRecord

# Python's \w leaves out Telugu vowel signs and would cut words into pieces,
# so the whole Telugu Unicode block is listed as well.
WORD = re.compile(r"[\w\u0C00-\u0C7F]+")

# Common words match almost every scheme and would hide the useful ones.
# "scheme" and "government" are here because every document is about them.
STOPWORDS = set(
    "a about am an and any are as at be can do does for from get give government have help how i "
    "in is it me my need of on or please scheme show tell that the there this to want "
    "we what which who will with you your "
    "నేను నాకు నా మీ ఏ ఏమిటి ఉన్నాయా ఉందా కోసం గురించి మరియు ఒక పథకం పథకాలు ప్రభుత్వ కావాలి చెప్పండి".split()
)

RRF_CONSTANT = 60  # usual value; it stops one first place from deciding everything


def tokenize(text: str) -> list[str]:
    tokens = []
    for word in WORD.findall(unicodedata.normalize("NFC", text).lower()):
        # Match simple English plurals: "farmers" and "farmer".
        if word.isascii() and len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
            word = word[:-1]
        if word not in STOPWORDS:
            tokens.append(word)
    return tokens


class PositiveBM25(BM25Okapi):
    """BM25 with the word-weight formula used by Lucene.

    The standard formula gives zero weight to a word found in half of the documents,
    so "Telangana" would have no effect on the ranking. This one is always positive.
    """

    def _calc_idf(self, nd):
        for word, count in nd.items():
            self.idf[word] = math.log(1 + (self.corpus_size - count + 0.5) / (count + 0.5))


def _card(record: SchemeRecord, language: str) -> str:
    texts = [record.name, record.summary, *record.benefits]
    return " ".join(getattr(text, language) for text in texts)


def _best_per_scheme(owners: list[int], scores, minimum: float) -> dict[int, float]:
    """A scheme is as relevant as its best piece of text."""
    best = {}
    for owner, score in zip(owners, scores):
        if score > minimum and score > best.get(owner, -math.inf):
            best[owner] = float(score)
    return best


def _ranked(scores: dict[int, float]) -> list[int]:
    return sorted(scores, key=scores.get, reverse=True)


def fuse(*rankings: list[int]) -> list[int]:
    """Reciprocal Rank Fusion. BM25 and vector scores use different scales, so
    only the positions are compared."""
    totals = {}
    for ranking in rankings:
        for position, item in enumerate(ranking, start=1):
            totals[item] = totals.get(item, 0) + 1 / (RRF_CONSTANT + position)
    return _ranked(totals)


class Search:
    """Without an embedder this is keyword search only."""

    def __init__(self, entries: list[Entry], embedder=None, min_similarity: float = 0.0):
        self.entries = entries
        self.embedder = embedder
        self.min_similarity = min_similarity

        pieces = [
            (i, f"{entry.record.name.en}: {chunk}")
            for i, entry in enumerate(entries)
            for chunk in entry.chunks
        ]
        keyword = [
            (i, " ".join([_card(e.record, "en"), _card(e.record, "te"), *e.record.keywords]))
            for i, e in enumerate(entries)
        ] + pieces
        self.keyword_owners = [owner for owner, _ in keyword]
        self.bm25 = PositiveBM25([tokenize(text) for _, text in keyword])

        if embedder:
            meaning = [
                (i, _card(e.record, language)) for i, e in enumerate(entries) for language in ("en", "te")
            ] + pieces
            self.semantic_owners = [owner for owner, _ in meaning]
            self.vectors = embedder.documents([text for _, text in meaning])

    def keyword_ranking(self, query: str) -> list[int]:
        scores = self.bm25.get_scores(tokenize(query))
        return _ranked(_best_per_scheme(self.keyword_owners, scores, 0))

    def semantic_scores(self, query: str) -> dict[int, float]:
        scores = self.vectors @ self.embedder.query(query)
        return _best_per_scheme(self.semantic_owners, scores, -1)

    def semantic_ranking(self, query: str) -> list[int]:
        # Vector search always finds a "nearest" scheme, so weak matches are dropped.
        scores = self.semantic_scores(query)
        return _ranked({i: s for i, s in scores.items() if s >= self.min_similarity})

    def search(self, query: str, limit: int = 5) -> list[Entry]:
        rankings = [self.keyword_ranking(query)]
        if self.embedder:
            rankings.append(self.semantic_ranking(query))
        return [self.entries[i] for i in fuse(*rankings)[:limit]]


def best_chunks(entry: Entry, query: str, limit: int = 3) -> list[str]:
    """The parts of one official document that fit the question best."""
    if len(entry.chunks) <= limit:
        return entry.chunks
    scores = PositiveBM25([tokenize(chunk) or [""] for chunk in entry.chunks]).get_scores(tokenize(query))
    chosen = np.argsort(-scores, kind="stable")[:limit]
    return [entry.chunks[i] for i in sorted(chosen)]
