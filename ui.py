import streamlit as st
st.write("Secret names:", list(st.secrets.keys()))
@st.cache_resource
def load_agent():
    from agent import run
    return run

run = load_agent()

st.set_page_config(page_title="Citation-Verified GraphRAG", layout="wide")
st.title("Citation-Verified GraphRAG for Finance")
st.caption("Every claim is checked against its cited source before you see it.")

q = st.text_input("Ask about RBI KYC rules or Goldman Sachs filings")

if st.button("Ask") and q:
    with st.spinner("Retrieving, answering and verifying..."):
        r = run(q)

    status = r["status"]
    score = r.get("verification", {}).get("grounded_score", 0.0)
    if status == "answered":
        st.success(f"Answered | grounded score {score}")
    elif status == "abstained":
        st.info("Abstained: the documents do not contain this answer.")
    else:
        st.warning(f"Needs human review | grounded score {score}")

    checks = {c["claim"]: c["verified"] for c in r.get("verification", {}).get("results", [])}
    for c in r["answer"].claims:
        mark = "✅" if checks.get(c.statement) else "⚠️"
        refs = sorted({f"{r['labels'][s]['doc']} p{r['labels'][s]['page']}" for s in c.sources if s in r["labels"]})
        st.markdown(f"{mark} {c.statement}")
        st.caption("Sources: " + ", ".join(refs))