from graph_retriever import graph_retrieve

for q in ["What was Goldman Sachs return on equity in 2025?",
          "What does CKYCR stand for in the KYC Master Direction?"]:
    print("\nQ:", q)
    for c in graph_retrieve(q, k=5, extra=3):
        print("-", c["doc"][:12], "p", c["page"], "|", c["text"][:100])