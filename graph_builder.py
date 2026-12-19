import json, re, pickle
from collections import Counter, defaultdict
import networkx as nx

chunks = json.load(open("data/chunks.json", encoding="utf-8"))
STOP = {"THE", "AND", "FOR", "ALL", "NOT", "PDF", "USD", "INR", "NET", "ANY",
        "ITS", "NOR", "ARE", "HAS", "CAN", "MAY", "ONE", "TWO", "SEC", "LLC"}

chunk_terms = {}
doc_freq = Counter()
for c in chunks:
    terms = {t for t in re.findall(r"\b[A-Z]{2,6}\b", c["text"]) if t not in STOP}
    chunk_terms[c["id"]] = terms
    doc_freq.update(terms)

keep = {t for t, n in doc_freq.items() if 5 <= n <= 150}

G = nx.Graph()
term_docs = defaultdict(set)
for c in chunks:
    G.add_node(c["id"], kind="chunk", doc=c["doc"], page=c["page"])
    for t in chunk_terms[c["id"]] & keep:
        G.add_node(t, kind="term")
        G.add_edge(c["id"], t)
        term_docs[t].add(c["doc"])

pickle.dump(G, open("data/graph.pkl", "wb"))

print("nodes:", G.number_of_nodes(), "edges:", G.number_of_edges(), "terms:", len(keep))
print("top terms:", doc_freq.most_common(40))
cross = [t for t in keep if len(term_docs[t]) > 1]
print("terms shared across documents:", cross[:30])