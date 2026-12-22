"""Cut documents into chunks. Every chunker returns pieces of the original text."""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Chunk:
    doc: str
    index: int
    text: str
    heading: str = ""

    @property
    def id(self):
        return f"{self.doc}#{self.index}"


SENTENCE = re.compile(r"(?<=[.!?۔؟])\s+(?=[A-Z0-9\"'(\u0600-\u06FF])|\n{2,}")
ABBREV = re.compile(r"\b(?:Mr|Mrs|Dr|Prof|etc|e\.g|i\.e|vs|No|Fig)\.$")


def sentences(text: str) -> list[str]:
    out: list[str] = []
    for part in SENTENCE.split(text):
        part = part.strip()
        if not part:
            continue
        if out and ABBREV.search(out[-1]):
            out[-1] += " " + part
        else:
            out.append(part)
    return out


def fixed(doc: str, text: str, size: int, overlap: int) -> list[Chunk]:
    """`size` words, the last `overlap` words are repeated in the next chunk."""
    words = list(re.finditer(r"\S+", text))
    step, out = max(1, size - overlap), []
    for i in range(0, len(words), step):
        part = words[i:i + size]
        out.append(Chunk(doc, len(out), text[part[0].start():part[-1].end()]))
        if i + size >= len(words):
            break
    return out


def by_sentence(doc: str, text: str, size: int, overlap: int) -> list[Chunk]:
    """Whole sentences up to `size` words, repeating sentences worth up to `overlap` words."""
    out, cur = [], []

    def count(rows):
        return sum(len(s.split()) for s in rows)
    for s in sentences(text):
        if cur and count(cur) + len(s.split()) > size:
            out.append(Chunk(doc, len(out), " ".join(cur)))
            keep: list[str] = []
            while cur and count(keep) + len(cur[-1].split()) <= overlap:
                keep.insert(0, cur.pop())
            cur = keep
        cur.append(s)
    if cur:
        out.append(Chunk(doc, len(out), " ".join(cur)))
    return out


def by_heading(doc: str, text: str, size: int, overlap: int) -> list[Chunk]:
    """Split at Markdown headings first, long sections are cut by sentences. The heading path is added to the text."""
    out, path, body = [], [], []

    def flush():
        content = "\n".join(body).strip()
        if content:
            title = " > ".join(t for _, t in path)
            for c in by_sentence(doc, content, size, overlap):
                out.append(Chunk(doc, len(out), (title + "\n" if title else "") + c.text, title))
        body.clear()
    code = False
    for line in text.splitlines():
        if line.startswith("```"):
            code = not code
        m = None if code else re.match(r"(#{1,6})\s+(.*)", line)
        if m:
            flush()
            level = len(m.group(1))
            while path and path[-1][0] >= level:
                path.pop()
            path.append((level, m.group(2).strip()))
        else:
            body.append(line)
    flush()
    return out


CHUNKERS = {"fixed": fixed, "sentence": by_sentence, "heading": by_heading}


def chunk(docs: dict[str, str], method="heading", size=120, overlap=20) -> list[Chunk]:
    if method not in CHUNKERS:
        raise ValueError(f"unknown chunker '{method}', use one of {', '.join(CHUNKERS)}")
    if size < 5 or not 0 <= overlap < size:
        raise ValueError("size must be at least 5 and overlap smaller than size")
    return [c for name, text in docs.items() for c in CHUNKERS[method](name, text, size, overlap)]
