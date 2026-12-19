from fastapi import FastAPI
from pydantic import BaseModel
from agent import run

app = FastAPI(title="Citation-Verified GraphRAG for Finance")

class Query(BaseModel):
    question: str

@app.post("/v1/ask")
def ask(q: Query):
    r = run(q.question)
    claims = []
    for c in r["answer"].claims:
        claims.append({
            "statement": c.statement,
            "sources": [{"doc": r["labels"][s]["doc"], "page": r["labels"][s]["page"]}
                        for s in c.sources if s in r["labels"]],
        })
    return {
        "question": q.question,
        "status": r["status"],
        "grounded_score": r.get("verification", {}).get("grounded_score", 0.0),
        "claims": claims,
        "claim_checks": r.get("verification", {}).get("results", []),
    }