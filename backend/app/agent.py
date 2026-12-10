"""Orchestrates: retrieve -> gate -> generate -> verify citations -> answer or refuse."""
import re
from . import config, llm
from .retrieval import Index, should_answer

index = Index().load()


def _sources(results, cited: set[int] | None = None):
    out = []
    for i, r in enumerate(results):
        c = r["chunk"]
        out.append({
            "n": i + 1, "title": c.title, "url": c.url, "department": c.department,
            "snippet": c.text[:420] + ("…" if len(c.text) > 420 else ""),
            "bm25": r["bm25"], "coverage": r["coverage"],
            "cited": (cited is None) or ((i + 1) in cited),
        })
    return out


def refusal(reason: str, results, qtoks):
    return {
        "status": "refused", "answer": config.IDK, "reason": reason,
        "confidence": 0.0, "sources": _sources(results, set()) if results else [],
        "trace": {"query_terms": qtoks, "gate": reason, "provider": llm.provider()},
    }


async def ask(question: str, departments: list[str] | None = None):
    question = question.strip()
    qtoks, results = index.search(question, config.TOP_K, departments)
    if not qtoks:
        return refusal("empty_or_stopword_only", [], qtoks)

    ok, why = should_answer(results, config.MIN_COVERAGE, config.MIN_BM25, config.MAX_UNSEEN)
    if not ok:
        return refusal(why, results, qtoks)

    text, used = await llm.generate(question, results)

    if "I_DONT_KNOW" in text.upper().replace(" ", "_") or text.strip().lower().startswith("i don't know"):
        return refusal("model_declined", results, qtoks) | {"trace": {"query_terms": qtoks, "gate": "model_declined", "provider": used}}

    cited = {int(n) for n in re.findall(r"\[(\d+)\]", text) if 1 <= int(n) <= len(results)}
    if not cited:  # grounding check: an answer with no citation is treated as ungrounded
        return refusal("ungrounded_no_citations", results, qtoks) | {"trace": {"query_terms": qtoks, "gate": "no_citations", "provider": used}}

    best_cov = max(r["coverage"] for r in results)
    return {
        "status": "answered", "answer": text, "reason": "ok",
        "confidence": round(min(1.0, best_cov), 2),
        "sources": _sources(results, cited),
        "trace": {"query_terms": qtoks, "gate": why, "provider": used, "cited": sorted(cited)},
    }
