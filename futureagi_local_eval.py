"""Run the official Future AGI Agent Learning Kit local evaluator.

No API key, account, or card is needed for local string metrics.
Install in a fresh venv: pip install agent-learning-kit==0.3.8
Then: python3 futureagi_local_eval.py
Writes futureagi_local_results.json.
"""
import json
from pathlib import Path

from fi.alk.evals import evaluate

ROWS = [json.loads(line) for line in Path("futureagi_export.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]

def keyword_for(row):
    if row["expect"] == "grounded" and row["context"]:
        return f"[{row['context'][0]}]"
    if row["expect"] == "escalate":
        return "petugas manusia" if "petugas manusia" in row["output"] else "human agent"
    return "katalog" if "katalog" in row["output"] else "catalog"

def main():
    results = []
    for row in ROWS:
        keyword = keyword_for(row)
        result = evaluate("contains", output=row["output"], keyword=keyword)
        results.append({
            "input": row["input"],
            "expect": row["expect"],
            "keyword": keyword,
            "score": result.score,
            "passed": bool(result.passed),
            "reason": result.reason,
            "status": result.status,
        })
    passed = sum(r["passed"] for r in results)
    summary = {
        "sdk": "agent-learning-kit==0.3.8",
        "metric": "contains (Future AGI local, no API key)",
        "total": len(results),
        "passed": passed,
        "failed": len(results) - passed,
        "pass_rate": round(passed / len(results) * 100, 2) if results else 0,
        "results": results,
    }
    Path("futureagi_local_results.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: summary[k] for k in ("sdk", "metric", "total", "passed", "failed", "pass_rate")}, indent=2))

if __name__ == "__main__":
    main()
