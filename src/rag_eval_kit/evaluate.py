"""Metrics and the experiment runner."""
from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass, field
from pathlib import Path

from .chunk import chunk
from .retrieve import Index


@dataclass
class Question:
    question: str
    evidence: list      # text pieces, each one should be found
    doc: str = ""


@dataclass
class Result:
    chunker: str
    retriever: str
    size: int
    chunks: int
    metrics: dict
    failures: list = field(default_factory=list)


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[*_`#|]", "", s)).strip().lower()


def load_docs(folder) -> dict[str, str]:
    base = Path(folder)
    if not base.is_dir():
        raise ValueError(f"{folder} is not a folder")
    docs = {p.relative_to(base).as_posix(): p.read_text(encoding="utf-8") for p in sorted(base.rglob("*")) if p.suffix in (".md", ".txt")}
    if not docs:
        raise ValueError(f"no .md or .txt files in {folder}")
    return docs


def load_questions(path, docs=None) -> list[Question]:
    out = []
    for n, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            r = json.loads(line)
            ev = r["evidence"]
            q = Question(r["question"], [ev] if isinstance(ev, str) else list(ev), r.get("doc", ""))
        except (ValueError, KeyError, TypeError) as e:
            raise ValueError(f"{path}:{n}: {e!r}") from None
        if docs is not None:
            pool = [docs[q.doc]] if q.doc in docs else [] if q.doc else list(docs.values())
            missing = [e for e in q.evidence if not any(norm(e) in norm(t) for t in pool)]
            if missing or not q.evidence:
                raise ValueError(f"{path}:{n}: evidence not found in {q.doc or 'any document'}: {missing or 'empty'}")
        out.append(q)
    if not out:
        raise ValueError(f"no questions in {path}")
    return out


def score_question(q: Question, hits, k) -> dict:
    """hits: chunks in ranked order. A chunk is relevant when it contains one of the evidence texts."""
    want = [norm(e) for e in q.evidence]
    found: set[int] = set()
    gains, first = [], 0
    for rank, c in enumerate(hits[:k], 1):
        text = norm(c.text)
        new = {i for i, e in enumerate(want) if e in text and (not q.doc or c.doc == q.doc)} - found
        gains.append(1 if new else 0)  # a repeat of the same evidence (overlap) gives nothing extra
        found |= new
        if new and not first:
            first = rank
    dcg = sum(g / math.log2(i + 2) for i, g in enumerate(gains))
    ideal = sum(1 / math.log2(i + 2) for i in range(min(max(1, sum(gains)), k)))
    ideal = max(ideal, sum(1 / math.log2(i + 2) for i in range(min(len(want), k)))) if len(found) < len(want) else ideal
    return {"hit": float(bool(found)), "recall": len(found) / len(want), "mrr": 1 / first if first else 0.0, "ndcg": dcg / ideal}


def run(docs, questions, chunker="heading", retriever="bm25", size=120, overlap=20, k=5) -> Result:
    chunks = chunk(docs, chunker, size, overlap)
    index = Index(chunks, retriever)
    rows, failures, read = [], [], 0
    for q in questions:
        hits = [c for c, _ in index.search(q.question, k)]
        read += sum(len(c.text.split()) for c in hits)
        s = score_question(q, hits, k)
        rows.append(s)
        if s["recall"] < 1:
            why = "the evidence is cut in two by the chunker" if any(
                not any(norm(e) in norm(c.text) for c in chunks) for e in q.evidence) else "ranked too low"
            failures.append({"question": q.question, "evidence": q.evidence, "why": why, "got": [c.id for c in hits]})
    m = {name: round(sum(r[name] for r in rows) / len(rows), 3) for name in ("hit", "recall", "mrr", "ndcg")}
    m["words"] = round(read / len(questions))
    return Result(chunker, retriever, size, len(chunks), m, failures)


def compare(docs, questions, chunkers, retrievers, sizes, overlap=20, k=5) -> list[Result]:
    out = [run(docs, questions, c, r, s, min(overlap, s // 3), k) for c in chunkers for r in retrievers for s in sizes]
    return sorted(out, key=lambda r: (-r.metrics["recall"], -r.metrics["mrr"], r.metrics["words"]))


def table(results: list[Result], k: int, markdown=False) -> str:
    head = ["chunker", "retriever", "size", "chunks", f"hit@{k}", f"recall@{k}", "MRR", f"nDCG@{k}", "words read"]
    rows = [[r.chunker, r.retriever, str(r.size), str(r.chunks), *(f"{r.metrics[m]:.3f}" for m in ("hit", "recall", "mrr", "ndcg")), str(r.metrics["words"])] for r in results]
    if markdown:
        return "\n".join("| " + " | ".join(x) + " |" for x in [head, ["---"] * 2 + ["---:"] * 7, *rows])
    width = [max(len(x[i]) for x in [head, *rows]) for i in range(len(head))]
    return "\n".join("  ".join(c.ljust(w) if i < 2 else c.rjust(w) for i, (c, w) in enumerate(zip(x, width))) for x in [head, *rows])
