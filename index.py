import json
import chromadb
from sentence_transformers import SentenceTransformer

chunks = json.load(open("data/chunks.json", encoding="utf-8"))
model = SentenceTransformer("all-MiniLM-L6-v2")

client = chromadb.PersistentClient(path="data/chroma")
try:
    client.delete_collection("regs")
except Exception:
    pass
col = client.create_collection("regs", metadata={"hnsw:space": "cosine"})

BATCH = 128
for i in range(0, len(chunks), BATCH):
    batch = chunks[i:i + BATCH]
    col.add(
        ids=[c["id"] for c in batch],
        documents=[c["text"] for c in batch],
        metadatas=[{"doc": c["doc"], "page": c["page"]} for c in batch],
        embeddings=model.encode([c["text"] for c in batch]).tolist(),
    )
    print(i + len(batch), "/", len(chunks))

print("indexed:", col.count())