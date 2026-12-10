"""Re-run the 25-question held-out test and save raw outputs.

Usage (from backend/):  python scripts/run_heldout.py
Writes tests/heldout_results_raw.json. Verdicts (right/wrong) are judged by a human
and recorded in docs/TEST_RESULTS.md - re-judge them after you change data or thresholds.
"""
import asyncio, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app import agent  # noqa: E402


async def main():
    qs = json.loads((ROOT / "tests" / "heldout_questions.json").read_text(encoding="utf-8"))
    out = []
    for x in qs:
        r = await agent.ask(x["q"])
        out.append({**x, "status": r["status"], "reason": r["reason"], "answer": r["answer"],
                    "cited": r["trace"].get("cited", []),
                    "top_source": r["sources"][0]["title"] if r["sources"] else None})
        print(f'{x["id"]:>2} expect={x["expect"]:<6} got={r["status"]:<8} {x["q"]}')
    (ROOT / "tests" / "heldout_results_raw.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    ok = sum(o["expect"] == ("answer" if o["status"] == "answered" else "refuse") for o in out)
    print(f"\nanswer-vs-refuse matched expectation: {ok}/{len(out)} (this does NOT check answer correctness)")


asyncio.run(main())
