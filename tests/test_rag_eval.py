import json
import math
from pathlib import Path

import pytest

from rag_eval_kit import BM25, Chunk, Index, Question, TfIdf, chunk, compare, load_docs, load_questions, run, score_question, table
from rag_eval_kit.chunk import sentences
from rag_eval_kit.cli import main
from rag_eval_kit.retrieve import stem

EX = Path(__file__).parent.parent / "examples"
DOCS = load_docs(EX / "docs")
QS = load_questions(EX / "questions.jsonl", DOCS)


def test_corpus_is_consistent():
    assert len(DOCS) == 8 and len(QS) == 60  # load_questions also checks that every evidence exists


def test_sentences():
    assert sentences("Dr. Khan left. He came back! Really? Yes") == ["Dr. Khan left.", "He came back!", "Really?", "Yes"]
    assert sentences("یہ پہلا جملہ ہے۔ یہ دوسرا ہے۔") == ["یہ پہلا جملہ ہے۔", "یہ دوسرا ہے۔"]


def test_fixed_chunks_cover_everything_with_overlap():
    text = " ".join(f"w{i}" for i in range(50))
    parts = chunk({"d": text}, "fixed", 20, 5)
    assert [c.text.split()[0] for c in parts] == ["w0", "w15", "w30"]
    assert parts[-1].text.endswith("w49")


def test_sentence_chunks_respect_the_size():
    text = " ".join(f"Sentence number {i} has seven words here." for i in range(20))
    for c in chunk({"d": text}, "sentence", 25, 8):
        assert len(c.text.split()) <= 25 and c.text.endswith(".")


def test_heading_chunks_carry_the_path_and_ignore_code():
    text = "# A\nintro text\n## B\nbody\n```\n# not a heading\n```\n# C\nend\n"
    parts = chunk({"d": text}, "heading")
    assert [c.heading for c in parts] == ["A", "A > B", "C"]
    assert "# not a heading" in parts[1].text


def test_bad_settings():
    for args in (("nope", 100, 10), ("fixed", 100, 100), ("fixed", 1, 0)):
        with pytest.raises(ValueError):
            chunk(DOCS, *args)
    with pytest.raises(ValueError):
        Index([], "nope")


def test_stem():
    assert stem("exams") == stem("exam") and stem("parking") == stem("parked") == "park"
    assert stem("class") == "class" and stem("bus") == "bus"


def test_bm25_by_hand():
    m = BM25(["cat cat dog", "dog bird fish"])
    s = m.scores("cat")
    idf = math.log(1 + (2 - 1 + 0.5) / 1.5)
    assert s[0] == pytest.approx(idf * 2 * 2.5 / (2 + 1.5)) and 1 not in s


def test_tfidf_is_a_cosine():
    m = TfIdf(["red apple", "green pear"])
    assert m.scores("red apple")[0] == pytest.approx(1.0)
    assert m.scores("unknownword") == {}


def hits(*texts):
    return [Chunk("d", i, t) for i, t in enumerate(texts)]


def test_metrics_by_hand():
    q = Question("?", ["alpha", "beta"])
    s = score_question(q, hits("x", "has Alpha", "y", "beta"), 3)
    assert (s["hit"], s["recall"], s["mrr"]) == (1, 0.5, 0.5)
    assert s["ndcg"] == pytest.approx((1 / math.log2(3)) / (1 + 1 / math.log2(3)))
    assert score_question(q, hits("alpha beta"), 3) == {"hit": 1, "recall": 1, "mrr": 1, "ndcg": 1}
    assert score_question(q, hits("x"), 3) == {"hit": 0, "recall": 0, "mrr": 0, "ndcg": 0}


def test_repeated_evidence_is_not_counted_twice():
    s = score_question(Question("?", ["alpha"]), hits("alpha", "alpha", "alpha"), 3)
    assert s["ndcg"] == 1


def test_evidence_must_be_in_the_right_document():
    assert score_question(Question("?", ["alpha"], "other"), hits("alpha"), 3)["hit"] == 0


def test_default_quality():
    r = run(DOCS, QS, k=5)
    assert r.metrics["recall"] >= 0.9
    assert all(f["why"] for f in r.failures)


def test_compare_is_sorted_and_printable():
    rs = compare(DOCS, QS, ["fixed", "heading"], ["bm25", "tfidf"], [60], k=3)
    assert [r.metrics["recall"] for r in rs] == sorted((r.metrics["recall"] for r in rs), reverse=True)
    assert table(rs, 3, markdown=True).count("\n") == 5


def test_cut_evidence_is_explained():
    r = run({"d": "one two three four five six seven eight nine ten"}, [Question("three four five six", ["four five six seven"])], "fixed", size=5, overlap=0)
    assert "cut in two" in r.failures[0]["why"]


def test_question_file_errors(tmp_path):
    f = tmp_path / "q.jsonl"
    f.write_text(json.dumps({"question": "a", "evidence": "not there"}))
    with pytest.raises(ValueError, match="evidence not found"):
        load_questions(f, DOCS)
    f.write_text("{bad")
    with pytest.raises(ValueError, match="q.jsonl:1"):
        load_questions(f)


def test_cli(capsys, tmp_path):
    docs, qs = str(EX / "docs"), str(EX / "questions.jsonl")
    assert main(["run", docs, qs, "--min-recall", "0.9"]) == 0
    assert main(["run", docs, qs, "--min-recall", "1.1"]) == 1
    assert main(["compare", docs, qs, "-c", "heading", "-r", "bm25", "-s", "100", "--json"]) == 0
    assert main(["search", docs, "library fine"]) == 0
    assert "library.md" in capsys.readouterr().out
    assert main(["run", str(tmp_path / "x"), qs]) == 2
