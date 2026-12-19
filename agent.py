from typing import TypedDict, Any
from langgraph.graph import StateGraph, END
from graph_retriever import graph_retrieve
from answer import llm
from verifier import verify

class State(TypedDict, total=False):
    question: str
    k: int
    attempt: int
    labels: dict
    answer: Any
    verification: dict
    status: str

def retrieve_node(s):
    chunks = graph_retrieve(s["question"], k=s["k"], extra=3)
    return {"labels": {f"S{i+1}": c for i, c in enumerate(chunks)}}

def generate_node(s):
    ctx = "\n\n".join(f"[{l}] ({c['doc']} p{c['page']}) {c['text']}" for l, c in s["labels"].items())
    out = llm([
        {"role": "system", "content": "Answer ONLY from the numbered sources. Break the answer into short claims, each citing the source labels that support it. If the sources do not contain the answer, set answerable to false and return no claims. Never use outside knowledge."},
        {"role": "user", "content": f"Sources:\n{ctx}\n\nQuestion: {s['question']}"},
    ])
    return {"answer": out}

def verify_node(s):
    return {"verification": verify(s["answer"], s["labels"])}

def route(s):
    if not s["answer"].answerable:
        return "abstain"
    if s["verification"]["grounded_score"] >= 0.8:
        return "accept"
    if s["attempt"] < 1:
        return "retry"
    return "escalate"

def retry_node(s):
    return {"k": s["k"] + 4, "attempt": s["attempt"] + 1}

def accept_node(s):   return {"status": "answered"}
def abstain_node(s):  return {"status": "abstained"}
def escalate_node(s): return {"status": "needs_human_review"}

g = StateGraph(State)
for name, fn in [("retrieve", retrieve_node), ("generate", generate_node), ("verify", verify_node),
                 ("retry", retry_node), ("accept", accept_node), ("abstain", abstain_node),
                 ("escalate", escalate_node)]:
    g.add_node(name, fn)
g.set_entry_point("retrieve")
g.add_edge("retrieve", "generate")
g.add_edge("generate", "verify")
g.add_conditional_edges("verify", route, {"accept": "accept", "abstain": "abstain",
                                          "retry": "retry", "escalate": "escalate"})
g.add_edge("retry", "retrieve")
for end in ("accept", "abstain", "escalate"):
    g.add_edge(end, END)
agent = g.compile()

def run(question):
    return agent.invoke({"question": question, "k": 5, "attempt": 0})

if __name__ == "__main__":
    for q in ["What documents are acceptable as proof of address under KYC?",
              "What was JPMorgan's net income in 2025?",
              "How do Goldman Sachs' AML obligations relate to KYC rules?"]:
        r = run(q)
        print("\nQ:", q)
        print("STATUS:", r["status"], "| attempts:", r["attempt"], "| grounded:", r.get("verification", {}).get("grounded_score"))
        for c in r["answer"].claims:
            print("-", c.statement)