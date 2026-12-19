import re, json, os, hashlib
from pydantic import BaseModel
from answer import client, MODEL, CACHE, answer, Answer, Claim

class Verdict(BaseModel):
    index: int
    supported: bool

class Verification(BaseModel):
    verdicts: list[Verdict]

def cached_call(messages):
    key = hashlib.md5(json.dumps(["verify", MODEL, messages]).encode()).hexdigest()
    cache = json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}
    if key in cache:
        return Verification.model_validate(cache[key])
    out = client.chat.completions.create(model=MODEL, response_model=Verification, messages=messages)
    cache[key] = out.model_dump()
    json.dump(cache, open(CACHE, "w", encoding="utf-8"))
    return out

def numbers_ok(statement, source_text):
    src = source_text.replace(",", "")
    nums = [n.replace(",", "").rstrip(".") for n in re.findall(r"\d[\d,\.]*", statement)]
    return all(n in src for n in nums)

def verify(out, labels):
    if not out.claims:
        return {"results": [], "grounded_score": 0.0}
    blocks, src_text = [], []
    for i, c in enumerate(out.claims):
        text = "\n".join(labels[s]["text"] for s in c.sources if s in labels)
        src_text.append(text)
        blocks.append(f"Claim {i}: {c.statement}\nCited source text: {text or '(none)'}")
    v = cached_call([
        {"role": "system", "content": "For each claim, decide strictly whether the cited source text directly states or clearly implies it. If the source does not contain it, or contradicts it, supported is false. Return one verdict per claim index."},
        {"role": "user", "content": "\n\n".join(blocks)},
    ])
    llm_ok = {x.index: x.supported for x in v.verdicts}
    results = []
    for i, c in enumerate(out.claims):
        ok = llm_ok.get(i, False) and numbers_ok(c.statement, src_text[i])
        results.append({"claim": c.statement, "verified": ok})
    score = sum(r["verified"] for r in results) / len(results)
    return {"results": results, "grounded_score": round(score, 2)}

if __name__ == "__main__":
    out, labels = answer("What was Goldman Sachs net revenue in 2025?")
    print("REAL:", verify(out, labels))
    fake = Answer(answerable=True, claims=[
        Claim(statement="Goldman Sachs net revenues were $99 billion in 2025.", sources=["S1"])])
    print("FAKE:", verify(fake, labels))