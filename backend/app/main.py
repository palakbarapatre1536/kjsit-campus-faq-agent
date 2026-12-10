from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from . import agent, config, llm
from .departments import DEPARTMENTS

app = FastAPI(title="KJSIT Campus FAQ Agent")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


class AskIn(BaseModel):
    question: str = Field(min_length=1, max_length=500)
    departments: list[str] | None = None


@app.post("/api/ask")
async def ask(body: AskIn):
    return await agent.ask(body.question, body.departments)


@app.get("/api/meta")
def meta():
    counts = {}
    for c in agent.index.chunks:
        counts[c.department] = counts.get(c.department, 0) + 1
    pages = {c.url for c in agent.index.chunks}
    return {
        "departments": [d for d in DEPARTMENTS if counts.get(d)],
        "chunks_by_department": counts,
        "chunks": len(agent.index.chunks),
        "pages": len(pages),
        "provider": llm.provider(),
        "thresholds": {"min_coverage": config.MIN_COVERAGE, "min_bm25": config.MIN_BM25, "max_unseen": config.MAX_UNSEEN, "top_k": config.TOP_K},
    }


@app.get("/api/health")
def health():
    return {"ok": True}


@app.get("/api/eval")
async def run_eval():
    """Live scoreboard for the 'proof' tab: runs the in-scope + out-of-scope question sets."""
    import json
    from pathlib import Path
    cases = json.loads((Path(__file__).resolve().parent.parent / "tests" / "eval_cases.json").read_text())
    rows = []
    for expected, qs in (("answered", cases["answer"]), ("refused", cases["refuse"])):
        for q in qs:
            r = await agent.ask(q)
            rows.append({"question": q, "expected": expected, "status": r["status"],
                         "reason": r["reason"], "pass": r["status"] == expected,
                         "cited": r["trace"].get("cited", [])})
    ok = sum(r["pass"] for r in rows)
    return {"total": len(rows), "passed": ok, "rows": rows}


# Serve the built React app if present (so `uvicorn app.main:app` alone is enough for a demo).
from pathlib import Path as _P
from fastapi.staticfiles import StaticFiles as _SF
_dist = _P(__file__).resolve().parent.parent.parent / "frontend" / "dist"
if _dist.exists():
    app.mount("/", _SF(directory=_dist, html=True), name="ui")
