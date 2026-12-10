"""Pure-python BM25 retrieval with an IDF-weighted *coverage* score used as the refusal gate."""
import json
import math
import re
from collections import Counter
from dataclasses import dataclass, field

from . import config
from .departments import classify

STOP = set("""a an the is are was were be been being of in on at to for from by with and or but if then so as it its this that
these those i you he she we they me my your our their what which who whom how when where why do does did can could should
would will shall may might have has had not no yes please tell about give know any there here also than into over under
more most some such only own same too very s t just me us""".split())

_tok = re.compile(r"[a-z0-9]+")

# Abbreviations students use that the website spells out.
ALIASES = {
    "ai": "artificial intelligence", "aids": "artificial intelligence data science",
    "aiml": "artificial intelligence machine learning", "extc": "electronics telecommunication",
    "entc": "electronics telecommunication", "comp": "computer", "comps": "computer",
    "kjsieit": "kjsit", "dse": "direct second year", "fe": "first year", "kt": "kt",
    "phd": "doctor philosophy phd", "mtech": "master technology", "btech": "bachelor technology",
}
# Words that carry no retrieval meaning for this corpus (don't penalise coverage).
GENERIC = {"taught", "teach", "subject", "offer", "available", "provide", "college", "institute",
           "kjsit", "kj", "somaiya", "list", "many", "much", "one", "get", "course", "study", "learn"}


def _stem1(w: str) -> str:
    for suf in ("ations", "ation", "ingly", "ings", "ing", "edly", "ed", "ies", "es", "s", "ly"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            return w[: -len(suf)] + ("y" if suf == "ies" else "")
    return w


def stem(w: str) -> str:
    """Apply until stable so 'timings' and 'timing' always land on the same stem."""
    for _ in range(3):
        n = _stem1(w)
        if n == w:
            break
        w = n
    return w


def expand_query(q: str) -> str:
    return " ".join(ALIASES.get(w, w) for w in _tok.findall(q.lower()))


def tokens(text: str, drop_stop: bool = True) -> list[str]:
    out = []
    for w in _tok.findall(text.lower()):
        if drop_stop and w in STOP:
            continue
        out.append(stem(w))
    return out


@dataclass
class Chunk:
    id: int
    url: str
    title: str
    department: str
    text: str
    toks: list[str] = field(default_factory=list, repr=False)


def chunk_text(text: str, max_words: int = 140, overlap: int = 25) -> list[str]:
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks, cur = [], []
    count = 0
    for p in paras:
        words = p.split()
        if count + len(words) > max_words and cur:
            chunks.append(" ".join(cur))
            tail = " ".join(" ".join(cur).split()[-overlap:])
            cur, count = [tail], len(tail.split())
        cur.append(p)
        count += len(words)
        while count > max_words * 1.6:  # very long paragraph
            ws = " ".join(cur).split()
            chunks.append(" ".join(ws[:max_words]))
            cur = [" ".join(ws[max_words - overlap:])]
            count = len(cur[0].split())
    if cur and " ".join(cur).strip():
        chunks.append(" ".join(cur))
    return [c for c in chunks if len(c.split()) >= 8]


class Index:
    k1, b = 1.5, 0.75

    def __init__(self):
        self.chunks: list[Chunk] = []
        self.df: Counter = Counter()
        self.avgdl = 1.0
        self.N = 0

    # ---- build -----------------------------------------------------------
    def load(self) -> "Index":
        pages = []
        if config.SEED_FILE.exists():
            pages += json.loads(config.SEED_FILE.read_text(encoding="utf-8"))
        if config.CRAWLED_FILE.exists():
            with open(config.CRAWLED_FILE, encoding="utf-8") as f:
                pages += [json.loads(l) for l in f if l.strip()]
        seen_urls = {}
        for p in pages:  # crawled data overrides seed for same URL
            seen_urls[p["url"]] = p
        cid = 0
        for p in seen_urls.values():
            dept = classify(p["url"], p.get("title", ""))
            for t in chunk_text(p["text"]):
                c = Chunk(cid, p["url"], p.get("title") or p["url"], dept, t)
                c.toks = tokens(f"{c.title} {c.title} {t}")
                self.chunks.append(c)
                cid += 1
        self.N = len(self.chunks)
        for c in self.chunks:
            for w in set(c.toks):
                self.df[w] += 1
        self.avgdl = (sum(len(c.toks) for c in self.chunks) / self.N) if self.N else 1.0
        return self

    # ---- scoring ---------------------------------------------------------
    def idf(self, w: str) -> float:
        n = self.df.get(w, 0)
        return math.log(1 + (self.N - n + 0.5) / (n + 0.5))

    def _bm25(self, qtoks: list[str], c: Chunk) -> float:
        tf = Counter(c.toks)
        dl = len(c.toks)
        s = 0.0
        for w in set(qtoks):
            f = tf.get(w, 0)
            if not f:
                continue
            s += self.idf(w) * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * dl / self.avgdl))
        return s

    def coverage(self, qtoks: list[str], c: Chunk) -> tuple[float, float]:
        """(coverage, unseen_share).
        coverage    = IDF-weighted share of the query's content words found in the chunk.
        unseen_share = IDF-weighted share of query words that appear NOWHERE in the corpus.
        A high unseen_share means the question asks about something the knowledge base has never mentioned."""
        if not qtoks:
            return 0.0, 1.0
        max_idf = self.idf("zzzz_unseen")
        have = set(c.toks)
        tot = got = unseen = 0.0
        for w in set(qtoks):
            known = w in self.df
            wt = self.idf(w) if known else max_idf
            tot += wt
            if w in have:
                got += wt
            if not known:
                unseen += wt
        return (got / tot, unseen / tot) if tot else (0.0, 1.0)

    def search(self, query: str, k: int = 5, departments: list[str] | None = None):
        qtoks = [t for t in tokens(expand_query(query)) if t not in GENERIC]
        pool = [c for c in self.chunks if not departments or c.department in departments]
        scored = [(self._bm25(qtoks, c), c) for c in pool]
        scored = [x for x in scored if x[0] > 0]
        scored.sort(key=lambda x: -x[0])
        top = scored[:k]
        results = []
        for s_, c in top:
            cov, uns = self.coverage(qtoks, c)
            results.append({"chunk": c, "bm25": round(s_, 3), "coverage": round(cov, 3), "unseen": round(uns, 3)})
        return qtoks, results


def should_answer(results, min_cov: float, min_bm25: float, max_unseen: float = 0.30) -> tuple[bool, str]:
    """The retrieval-side refusal gate. Returns (ok, reason)."""
    if not results:
        return False, "no_match"
    if results[0]["unseen"] > max_unseen:
        return False, f"unknown_terms({results[0]['unseen']:.2f}>{max_unseen})"
    best = max(results, key=lambda r: r["coverage"])
    if best["coverage"] < min_cov:
        return False, f"low_coverage({best['coverage']:.2f}<{min_cov})"
    if results[0]["bm25"] < min_bm25:
        return False, f"low_bm25({results[0]['bm25']:.2f}<{min_bm25})"
    return True, "ok"
