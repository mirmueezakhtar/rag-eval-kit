# rag-eval-kit

![tests](https://github.com/mirmueezakhtar/rag-eval-kit/actions/workflows/tests.yml/badge.svg)

When a RAG chatbot gives a wrong answer, the LLM usually gets the blame. Often the right paragraph was never sent to it. This tool checks only that part: for a list of questions, does the retriever bring back the text that contains the answer?

You give it a folder of documents and a file of questions. It tries different ways to cut and search the documents, and shows which one works best for your data. Offline, no API keys, no dependencies.

```
$ rag-eval-kit compare examples/docs examples/questions.jsonl -k 3
chunker   retriever  size  chunks  hit@3  recall@3    MRR  nDCG@3  words read
fixed     bm25        120      17  0.950     0.950  0.900   0.910         276
sentence  bm25        120      17  0.950     0.950  0.892   0.904         259
...
heading   bm25        120      40  0.933     0.933  0.850   0.869         103
```

The last column matters as much as the first ones. Here cutting by headings finds almost the same answers while the LLM reads 103 words per question and not 276.

## Install

```bash
pip install git+https://github.com/mirmueezakhtar/rag-eval-kit
```

## Your own data

Documents: a folder with `.md` or `.txt` files.

Questions: one JSON object per line. `evidence` is a short piece of text, copied from the document, that contains the answer.

```json
{"question": "What happens if my attendance is 70 percent?", "doc": "exams.md", "evidence": "less than 75% attendance"}
{"question": "Which fines are charged per day?", "evidence": ["late fee of Rs 200 per day", "Rs 10 per day"]}
```

`doc` is optional. With a list, all pieces have to be found. Because the evidence is text and not a chunk number, the same question file works for every chunk size. If a piece does not exist in the documents, you get an error with the line number.

30 to 50 questions are enough to see differences. Write them the way users ask, not by copying words from the text.

## Find out why it fails

```
$ rag-eval-kit run examples/docs examples/questions.jsonl -k 3
heading  bm25        120      40  0.933     0.933  0.850   0.869         103

missed: What is the allowed plagiarism percentage?
  reason:   ranked too low
  expected: similarity index must stay below 19%
  got:      hostel.md#3, hostel.md#4, it-services.md#4
```

Two reasons are possible. *Ranked too low* means the text exists but the search did not find it; here the document says "similarity index" and the user says "plagiarism". That is the typical case where embeddings or a synonym list help. *Cut in two* means the chunker split the answer, so use bigger chunks or more overlap.

`rag-eval-kit search docs "my query"` shows the chunks for one query. `--min-recall 0.9` makes `run` exit with 1 when quality drops, for CI.

## What is included

**Chunkers:** `fixed` (words with overlap), `sentence` (whole sentences, also Urdu), `heading` (Markdown sections, the heading path is added to each chunk).

**Retrievers**, all written from scratch in `retrieve.py`: `bm25`, `tfidf` (cosine), `trigram` (three letter pieces, good for typos), `fusion` (BM25 and trigrams joined by reciprocal rank).

**Metrics:**

| Name | Question it answers |
|---|---|
| hit@k | was at least one piece of evidence in the first k chunks? |
| recall@k | how much of the evidence was found? |
| MRR | how high was the first good chunk? 1.0 is first place, 0.5 second |
| nDCG@k | are the good chunks near the top? |
| words read | how much text the LLM gets per question |

## Test your own retriever

```python
from rag_eval_kit import chunk, load_docs, load_questions, score_question

docs = load_docs("docs")
chunks = chunk(docs, "heading")
for q in load_questions("questions.jsonl", docs):
    hits = my_vector_search(q.question, chunks)      # list of Chunk, best first
    print(score_question(q, hits, k=5))
```

## Limitations

- It measures retrieval only. For the quality of the final answer look at [Ragas](https://github.com/explodinggradients/ragas).
- No embedding model is included, to keep it offline and small. Use the function above to compare yours with the BM25 baseline. It is a hard baseline to beat on keyword-like questions.
- The sample handbook is made up and has 8 short documents, so its numbers say nothing about large collections.

## Tests

```bash
pip install -e ".[dev]"
pytest
```

BM25, nDCG and MRR are tested against values worked out by hand.

## License

MIT
