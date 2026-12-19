import os, json, hashlib
from dotenv import load_dotenv
from openai import OpenAI
import instructor
from pydantic import BaseModel, Field
from retriever import retrieve

load_dotenv()
def get_key():
    key = os.getenv("GROQ_API_KEY")
    if key:
        return key
    try:
        import streamlit as st
        return st.secrets["GROQ_API_KEY"]
    except Exception:
        return None

client = instructor.from_openai(
    OpenAI(api_key=get_key(), base_url="https://api.groq.com/openai/v1"),
    mode=instructor.Mode.JSON,
)
MODEL = "openai/gpt-oss-20b"
CACHE = "data/llm_cache.json"

class Claim(BaseModel):
    statement: str = Field(description="One factual statement taken from the sources")
    sources: list[str] = Field(description="Source labels supporting it, e.g. ['S1','S3']")

class Answer(BaseModel):
    answerable: bool = Field(description="False if the sources do not contain the answer")
    claims: list[Claim]

def llm(messages):
    key = hashlib.md5(json.dumps([MODEL, messages]).encode()).hexdigest()
    cache = json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}
    if key in cache:
        return Answer.model_validate(cache[key])
    out = client.chat.completions.create(model=MODEL, response_model=Answer, messages=messages)
    cache[key] = out.model_dump()
    json.dump(cache, open(CACHE, "w", encoding="utf-8"))
    return out

def answer(question, k=5):
    chunks = retrieve(question, k)
    labels = {f"S{i+1}": c for i, c in enumerate(chunks)}
    ctx = "\n\n".join(f"[{l}] ({c['doc']} p{c['page']}) {c['text']}" for l, c in labels.items())
    out = llm([
        {"role": "system", "content": "Answer ONLY from the numbered sources. Break the answer into short claims, each citing the source labels that support it. If the sources do not contain the answer, set answerable to false and return no claims. Never use outside knowledge."},
        {"role": "user", "content": f"Sources:\n{ctx}\n\nQuestion: {question}"},
    ])
    return out, labels

if __name__ == "__main__":
    for q in ["What documents are acceptable for customer identification under KYC?",
              "What was JPMorgan's net income in 2025?"]:
        out, labels = answer(q)
        print("\nQ:", q, "| answerable:", out.answerable)
        for c in out.claims:
            refs = ", ".join(f"{labels[s]['doc'][:12]} p{labels[s]['page']}" for s in c.sources if s in labels)
            print("-", c.statement, f"[{refs}]")