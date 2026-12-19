import json
import chromadb
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer
import re

chunks = json.load(open("data/chunks.json", encoding="utf-8"))
by_id = {c["id"]: c for c in chunks}
model = SentenceTransformer("all-MiniLM-L6-v2")
col = chromadb.PersistentClient(path="data/chroma").get_collection("regs")

def tok(s):
    return re.findall(r"\w+", s.lower())

bm25 = BM25Okapi([tok(c["text"]) for c in chunks])

def retrieve(query, k=5):
    # vector ranking
    v = col.query(query_embeddings=model.encode([query]).tolist(), n_results=20)
    vec_ids = v["ids"][0]
    # keyword ranking
    scores = bm25.get_scores(tok(query))
    bm_ids = [chunks[i]["id"] for i in sorted(range(len(chunks)), key=lambda i: -scores[i])[:20]]
    # reciprocal rank fusion
    fused = {}
    for ranking in (vec_ids, bm_ids):
        for r, cid in enumerate(ranking):
            fused[cid] = fused.get(cid, 0) + 1 / (60 + r)
    ranked = sorted(fused, key=fused.get, reverse=True)
    top, seen_pages = [], set()
    for cid in ranked:
        key = (by_id[cid]["doc"], by_id[cid]["page"])
        if key in seen_pages:
            continue
        seen_pages.add(key)
        top.append(cid)
        if len(top) == k:
            break
    return [by_id[cid] for cid in top]

if __name__ == "__main__":
    for q in ["What documents are acceptable for customer identification under KYC?",
              "What was Goldman Sachs net revenue in 2025?"]:
        print("\nQ:", q)
        for c in retrieve(q, 3):
            print(f"- {c['doc']} p{c['page']}: {c['text'][:120]}...")