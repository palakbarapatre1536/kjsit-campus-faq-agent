"""Free-tier LLM clients (Groq, Gemini) + an offline extractive fallback. No paid service required."""
import re
import httpx

from . import config
from .retrieval import tokens

SYSTEM = """You are the KJSIT Campus FAQ Agent for K J Somaiya Institute of Technology, Sion, Mumbai.
Rules you must follow without exception:
1. Answer ONLY using the numbered CONTEXT passages. Never use outside knowledge.
2. Cite every fact with its passage number like [1] or [2].
3. If the context does not contain the answer, reply with exactly: I_DONT_KNOW
4. Do not guess, do not extrapolate numbers, dates or fees. If a detail is missing, say it is not in the provided information.
5. Be concise and friendly. Use short paragraphs or bullets."""


def build_prompt(question: str, results) -> str:
    ctx = "\n\n".join(f"[{i+1}] ({r['chunk'].title}) {r['chunk'].text}" for i, r in enumerate(results))
    return f"CONTEXT:\n{ctx}\n\nQUESTION: {question}\n\nANSWER (cite passages, or reply I_DONT_KNOW):"


def provider() -> str:
    if config.GROQ_API_KEY:
        return "groq"
    if config.GEMINI_API_KEY:
        return "gemini"
    return "offline"


async def _groq(prompt: str) -> str:
    async with httpx.AsyncClient(timeout=40) as c:
        r = await c.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {config.GROQ_API_KEY}"},
            json={"model": config.GROQ_MODEL, "temperature": 0,
                  "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}]},
        )
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"].strip()


async def _gemini(prompt: str) -> str:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{config.GEMINI_MODEL}:generateContent"
    async with httpx.AsyncClient(timeout=40) as c:
        r = await c.post(
            url, params={"key": config.GEMINI_API_KEY},
            json={"systemInstruction": {"parts": [{"text": SYSTEM}]},
                  "contents": [{"role": "user", "parts": [{"text": prompt}]}],
                  "generationConfig": {"temperature": 0}},
        )
        r.raise_for_status()
        return r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()


# split on sentence ends, but not inside a.m. / p.m. / Dr. / Mr. / Shri.
_SENT = re.compile(r"(?<!a\.m)(?<!p\.m)(?<!Dr)(?<!Mr)(?<!Shri)(?<=[.!?])\s+(?=[A-Z0-9])|\n")


def extractive(question: str, results) -> str:
    """Offline mode: return the best-matching sentences verbatim, each tagged with its source number."""
    q = set(tokens(question))
    cands = []
    for i, r in enumerate(results):
        for s in _SENT.split(r["chunk"].text):
            s = s.strip()
            if len(s.split()) < 4:
                continue
            ov = len(q & set(tokens(s)))
            if ov:
                cands.append((ov, -i, s, i + 1))
    cands.sort(reverse=True)
    picked = cands[:3]
    if not picked:
        return "I_DONT_KNOW"
    return "\n".join(f"• {s} [{n}]" for _, _, s, n in picked)


async def generate(question: str, results) -> tuple[str, str]:
    prompt = build_prompt(question, results)
    p = provider()
    try:
        if p == "groq":
            return await _groq(prompt), "groq"
        if p == "gemini":
            return await _gemini(prompt), "gemini"
    except Exception as e:  # free-tier rate limit / network -> degrade gracefully, stay grounded
        return extractive(question, results), f"offline (fallback: {type(e).__name__})"
    return extractive(question, results), "offline"
