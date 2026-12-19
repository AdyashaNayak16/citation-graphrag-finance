import os, json
from pypdf import PdfReader

DOCS_DIR = "docs"
OUT = "data/pages.json"

pages = []
for fname in sorted(os.listdir(DOCS_DIR)):
    if not fname.lower().endswith(".pdf"):
        continue
    reader = PdfReader(os.path.join(DOCS_DIR, fname))
    for i, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if text:
            pages.append({"doc": fname, "page": i, "text": text})
    print(fname, len(reader.pages), "pages")

os.makedirs("data", exist_ok=True)
json.dump(pages, open(OUT, "w",encoding="utf-8"), ensure_ascii=False)
print("total pages with text:", len(pages))