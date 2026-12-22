from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict

from . import Index, __version__, chunk, compare, load_docs, load_questions, run, table
from .chunk import CHUNKERS
from .retrieve import RETRIEVERS


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="rag-eval-kit", description="Measure how well your RAG retrieval finds the right text.")
    ap.add_argument("--version", action="version", version=__version__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def add(name, help, many):
        p = sub.add_parser(name, help=help)
        p.add_argument("docs", help="folder with .md and .txt files")
        if name != "search":
            p.add_argument("questions", help="JSONL file with question, evidence and optional doc")
        else:
            p.add_argument("query")
        n = {"nargs": "+"} if many else {}
        p.add_argument("-c", "--chunker", choices=CHUNKERS, default=list(CHUNKERS) if many else "heading", **n)
        p.add_argument("-r", "--retriever", choices=RETRIEVERS, default=list(RETRIEVERS) if many else "bm25", **n)
        p.add_argument("-s", "--size", type=int, default=[60, 120] if many else 120, help="chunk size in words", **n)
        p.add_argument("--overlap", type=int, default=20)
        p.add_argument("-k", type=int, default=5, help="how many chunks go to the LLM")
        return p
    p = add("compare", "try all combinations and rank them", True)
    p.add_argument("--markdown", action="store_true")
    p.add_argument("--json", action="store_true")
    p = add("run", "one combination, with the questions that failed", False)
    p.add_argument("--min-recall", type=float, help="exit 1 when recall is below this, for CI")
    add("search", "look at the chunks for one query", False)
    a = ap.parse_args(argv)
    try:
        docs = load_docs(a.docs)
        if a.cmd == "search":
            for c, s in Index(chunk(docs, a.chunker, a.size, a.overlap), a.retriever).search(a.query, a.k):
                print(f"{s:.3f}  {c.id}\n       {' '.join(c.text.split())[:220]}\n")
            return 0
        questions = load_questions(a.questions, docs)
        if a.cmd == "compare":
            results = compare(docs, questions, a.chunker, a.retriever, a.size, a.overlap, a.k)
            print(json.dumps([asdict(r) for r in results], indent=2, ensure_ascii=False) if a.json else table(results, a.k, a.markdown))
            return 0
        r = run(docs, questions, a.chunker, a.retriever, a.size, a.overlap, a.k)
        print(table([r], a.k))
        for f in r.failures:
            print(f"\nmissed: {f['question']}\n  reason:   {f['why']}\n  expected: {' / '.join(f['evidence'])}\n  got:      {', '.join(f['got']) or 'nothing'}")
        return int(a.min_recall is not None and r.metrics["recall"] < a.min_recall)
    except (ValueError, OSError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
