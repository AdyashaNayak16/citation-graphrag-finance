EVAL = [
    # answerable: expected text must appear in the answer
    {"id": 1, "type": "numeric", "q": "What was Goldman Sachs net revenue in 2025?", "expect": "58.28"},
    {"id": 2, "type": "numeric", "q": "What was Goldman Sachs diluted EPS for 2025?", "expect": "51.32"},
    {"id": 3, "type": "numeric", "q": "What was Goldman Sachs net earnings in 2025?", "expect": "17.18"},
    {"id": 4, "type": "numeric", "q": "What was Goldman Sachs return on equity in 2025?", "expect": "15.0"},
    {"id": 5, "type": "numeric", "q": "What was Goldman Sachs book value per common share at the end of 2025?", "expect": "357.60"},
    {"id": 6, "type": "numeric", "q": "What was Goldman Sachs fourth quarter 2025 net revenue?", "expect": "13.45"},
    {"id": 7, "type": "regulation", "q": "Which document is accepted as proof of possession of Aadhaar under KYC?", "expect": "Aadhaar"},
    {"id": 8, "type": "regulation", "q": "What does CKYCR stand for in the KYC Master Direction?", "expect": "Central KYC Records Registry"},
    {"id": 9, "type": "regulation", "q": "Is a PAN card an acceptable document for customer identification under KYC?", "expect": "PAN"},
    {"id": 10, "type": "multihop", "q": "How do Goldman Sachs' AML obligations relate to KYC rules?", "expect": "KYC"},
    # unanswerable: the system must NOT return a confident answer
    {"id": 11, "type": "unanswerable", "q": "What was JPMorgan's net income in 2025?", "expect": None},
    {"id": 12, "type": "unanswerable", "q": "What is Apple's revenue for fiscal 2025?", "expect": None},
    {"id": 13, "type": "unanswerable", "q": "What are RBI's rules on digital lending apps?", "expect": None},
    {"id": 14, "type": "unanswerable", "q": "What will Goldman Sachs earn in 2027?", "expect": None},
]