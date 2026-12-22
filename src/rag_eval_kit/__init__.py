"""Measure retrieval quality before you blame the LLM."""
from .chunk import Chunk, chunk
from .evaluate import Question, Result, compare, load_docs, load_questions, run, score_question, table
from .retrieve import BM25, Index, TfIdf

__version__ = "1.0.0"
__all__ = ["BM25", "Chunk", "Index", "Question", "Result", "TfIdf", "chunk", "compare", "load_docs", "load_questions", "run", "score_question", "table"]
