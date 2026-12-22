"""Retrievers written from scratch: BM25, TF-IDF cosine, character n-grams and a rank fusion of two."""
from __future__ import annotations

import math
import re
from collections import Counter, defaultdict

STOP = set("a an and are as at be been but by can did do does for from had has have how i if in into is it its many much must no not of on or our "
           "should so than that the their them then there these they this to was we were what when where which who whom why will with would you your".split())


def stem(w: str) -> str:
    """Light stemmer: plural, -ing, -ed. Enough to match 'exams' with 'exam'."""
    if len(w) <= 3 or not w.isascii():
        return w
    for end, new in (("ies", "y"), ("sses", "ss"), ("ing", ""), ("ed", ""), ("es", ""), ("s", "")):
        if w.endswith(end) and len(w) - len(end) >= 3 and not w.endswith("ss"):
            w = w[: -len(end)] + new
            break
    return w[:-1] if w.endswith("e") and len(w) > 4 else w


def words(text: str) -> list[str]:
    return [stem(w) for w in re.findall(r"\w+", text.lower()) if w not in STOP]


def trigrams(text: str) -> list[str]:
    s = " " + " ".join(re.findall(r"\w+", text.lower())) + " "
    return [s[i:i + 3] for i in range(len(s) - 2)]


class BM25:
    def __init__(self, texts, k1=1.5, b=0.75, tokenizer=words):
        self.k1, self.b, self.tok = k1, b, tokenizer
        self.post = defaultdict(list)
        self.length = []
        for i, t in enumerate(texts):
            c = Counter(tokenizer(t))
            self.length.append(sum(c.values()))
            for w, n in c.items():
                self.post[w].append((i, n))
        self.n = len(self.length)
        self.avg = sum(self.length) / self.n if self.n else 1

    def scores(self, query) -> dict[int, float]:
        out: dict[int, float] = defaultdict(float)
        for w in set(self.tok(query)):
            hits = self.post.get(w, ())
            idf = math.log(1 + (self.n - len(hits) + 0.5) / (len(hits) + 0.5))
            for i, tf in hits:
                out[i] += idf * tf * (self.k1 + 1) / (tf + self.k1 * (1 - self.b + self.b * self.length[i] / (self.avg or 1)))
        return out


class TfIdf:
    """Cosine similarity of log-scaled TF-IDF vectors."""

    def __init__(self, texts, tokenizer=words):
        self.tok = tokenizer
        counts = [Counter(tokenizer(t)) for t in texts]
        df = Counter(w for c in counts for w in c)
        self.idf = {w: math.log((1 + len(counts)) / (1 + n)) + 1 for w, n in df.items()}
        self.post = defaultdict(list)
        for i, c in enumerate(counts):
            for w, x in self._vec(c).items():
                self.post[w].append((i, x))

    def _vec(self, counts):
        v = {w: (1 + math.log(n)) * self.idf[w] for w, n in counts.items() if w in self.idf}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1
        return {w: x / norm for w, x in v.items()}

    def scores(self, query):
        out: dict[int, float] = defaultdict(float)
        for w, x in self._vec(Counter(self.tok(query))).items():
            for i, y in self.post[w]:
                out[i] += x * y
        return out


class Fusion:
    """Reciprocal rank fusion of BM25 words and character trigrams (helps with typos and word forms)."""

    def __init__(self, texts, k=60):
        self.parts, self.k = [BM25(texts), TfIdf(texts, trigrams)], k

    def scores(self, query):
        out: dict[int, float] = defaultdict(float)
        for part in self.parts:
            s = part.scores(query)
            for rank, i in enumerate(sorted(s, key=lambda i: (-s[i], i)), 1):
                out[i] += 1 / (self.k + rank)
        return out


RETRIEVERS = {"bm25": BM25, "tfidf": TfIdf, "trigram": lambda texts: TfIdf(texts, trigrams), "fusion": Fusion}


class Index:
    def __init__(self, chunks, method="bm25"):
        if method not in RETRIEVERS:
            raise ValueError(f"unknown retriever '{method}', use one of {', '.join(RETRIEVERS)}")
        self.chunks = chunks
        self.model = RETRIEVERS[method]([c.text for c in chunks])

    def search(self, query, k=5):
        s = self.model.scores(query)
        return [(self.chunks[i], s[i]) for i in sorted(s, key=lambda i: (-s[i], i))[:k]]
