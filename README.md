# Citation-Verified GraphRAG for Finance

A question-answering agent over RBI KYC regulations and Goldman Sachs filings that only shows answers it can back up: every claim carries page-level citations and is verified against its source before you see it.

## How it works

1. **Hybrid retrieval**: vector search (MiniLM + ChromaDB) and keyword search (BM25), merged with reciprocal rank fusion.
2. **Knowledge graph expansion**: chunks are linked through shared regulatory terms (AML, KYC, CDD...), pulling in related rules across documents.
3. **Grounded generation**: the LLM answers only from numbered sources, in claim-by-claim form with citations.
4. **Claim verification**: each claim is checked against its cited text by an LLM judge plus an exact number match.
5. **LangGraph agent**: retrieve, generate, verify, then route:
   - verified: answer
   - not in documents: abstain
   - weakly grounded: retry with wider retrieval, then escalate to human review

## Evaluation

14 questions: numeric facts, regulation lookups, multi-hop, and unanswerable.

| Metric | Result |
|---|---|
| Answer accuracy | 0.90 |
| Safe abstain rate | 1.00 |
| Avg grounded score | 0.90 |

## Run it

```bash
pip install -r requirements.txt
# add GROQ_API_KEY to .env, put PDFs in docs/
python ingest.py && python chunk.py && python index.py && python graph_builder.py
uvicorn main:app --reload
streamlit run ui.py
python run_eval.py
```

## Stack

LangGraph, ChromaDB, sentence-transformers, rank-bm25, NetworkX, FastAPI, Streamlit, Instructor, Groq.

## Limitations

Small corpus (RBI KYC Master Direction, Goldman Sachs 10-K and Q4 2025 results), free-tier LLM limits, LLM-as-judge verification can be wrong.
Known miss: one numeric question (Goldman Sachs ROE) abstained because retrieval missed the right 10-K page; the system refused instead of guessing.