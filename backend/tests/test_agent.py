import asyncio, json, pathlib
from app import agent

CASES = json.loads((pathlib.Path(__file__).parent / "eval_cases.json").read_text())


def run(q):
    return asyncio.run(agent.ask(q))


def test_in_scope_answered_with_citations():
    for q in CASES["answer"]:
        r = run(q)
        assert r["status"] == "answered", f"should answer: {q} ({r['reason']})"
        assert r["trace"]["cited"], f"no citation: {q}"


def test_out_of_scope_refused():
    for q in CASES["refuse"]:
        r = run(q)
        assert r["status"] == "refused", f"should refuse: {q}"
        assert r["answer"].startswith("I don't know")


def test_sources_reference_real_chunks():
    r = run("What are the library timings?")
    assert all(s["url"].startswith("https://kjsit") for s in r["sources"])


def test_department_scope_filter():
    r = asyncio.run(agent.ask("What are the library timings?", ["Examination"]))
    assert r["status"] == "refused"
