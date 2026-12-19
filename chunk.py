import json

pages = json.load(open("data/pages.json", encoding="utf-8"))
SIZE, OVERLAP = 900, 150

chunks = []
for p in pages:
    text = " ".join(p["text"].split())
    start = 0
    while start < len(text):
        piece = text[start:start + SIZE]
        if len(piece) > 100:
            chunks.append({
                "id": f"{p['doc']}::p{p['page']}::c{len(chunks)}",
                "doc": p["doc"],
                "page": p["page"],
                "text": piece,
            })
        start += SIZE - OVERLAP

json.dump(chunks, open("data/chunks.json", "w", encoding="utf-8"), ensure_ascii=False)
print("total chunks:", len(chunks))