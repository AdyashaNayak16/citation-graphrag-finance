import json, time
from eval_set import EVAL
from agent import run

rows = []
for e in EVAL:
    try:
        r = run(e["q"])
    except Exception as ex:
        print("Stopped at question", e["id"], "-", str(ex)[:120])
        print("Rerun later, the cache will resume from here.")
        break

    text = " ".join(c.statement for c in r["answer"].claims)
    score = r.get("verification", {}).get("grounded_score", 0.0)

    if e["expect"] is not None:
        correct = r["status"] == "answered" and e["expect"].lower() in text.lower()
    else:
        correct = r["status"] in ("abstained", "needs_human_review")

    rows.append({"id": e["id"], "type": e["type"], "correct": bool(correct),
                 "status": r["status"], "grounded": score})
    print(e["id"], e["type"], "PASS" if correct else "FAIL", r["status"], score)
    time.sleep(3)

if not rows:
    raise SystemExit("No results yet, rerun later.")

ans = [r for r in rows if r["type"] != "unanswerable"]
una = [r for r in rows if r["type"] == "unanswerable"]
summary = {
    "answer_accuracy": round(sum(r["correct"] for r in ans) / len(ans), 3) if ans else None,
    "safe_abstain_rate": round(sum(r["correct"] for r in una) / len(una), 3) if una else None,
    "avg_grounded_score": round(sum(r["grounded"] for r in ans) / len(ans), 3) if ans else None,
    "questions_run": len(rows),
}
print(summary)
json.dump({"summary": summary, "rows": rows}, open("data/eval_results.json", "w"), indent=2)