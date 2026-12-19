import pickle, json
from retriever import retrieve, by_id

G = pickle.load(open("data/graph.pkl", "rb"))
NOISE = {"ENDED", "YEAR", "VI", "VII", "II", "III", "IV", "AI", "USA", "LLP", "GS", "EPS", "ROE", "NYSE"}

def expand(chunks, extra=3):
    seen = {c["id"] for c in chunks}
    scores = {}
    for c in chunks:
        for term in G.neighbors(c["id"]):
            if term in NOISE:
                continue
            for nb in G.neighbors(term):
                if nb not in seen:
                    scores[nb] = scores.get(nb, 0) + 1
    base_docs = {c["doc"] for c in chunks}
    for nb in scores:
        if by_id[nb]["doc"] not in base_docs:
            scores[nb] *= 3
    best = sorted(scores, key=scores.get, reverse=True)[:extra]
    return [by_id[i] for i in best]

def graph_retrieve(query, k=5, extra=3):
    base = retrieve(query, k)
    return base + expand(base, extra)

if __name__ == "__main__":
    q = "What anti-money laundering obligations apply to banks?"
    base = retrieve(q, 3)
    print("BASE:")
    for c in base:
        print("-", c["doc"][:15], "p", c["page"])
    print("GRAPH-ADDED:")
    for c in expand(base, 3):
        print("-", c["doc"][:15], "p", c["page"], "|", c["text"][:90])