# KJSIT Campus FAQ Agent

An assistant that answers questions **only** from official K J Somaiya Institute of Technology (KJSIT) pages
and says **"I don't know"** otherwise.

| It proves | How |
|---|---|
| **Grounding** | The LLM sees only retrieved passages, must cite them `[1]`, and an answer with no citation is rejected. |
| **Retrieval** | Pure-Python BM25 over chunked site pages + PDFs, with abbreviation aliases (AI → artificial intelligence, EXTC …). |
| **Refusal** | 3 gates: unknown-terms, keyword-coverage, and the model's own `I_DONT_KNOW`. A **Proof** tab runs 10 answerable + 10 must-refuse questions live. |

**Costs nothing.** No paid API. Choose one:
- **Offline mode** (default, no key at all): returns the best matching sentences verbatim, with citations.
- **Groq free tier** – key at https://console.groq.com/keys (no card)
- **Google Gemini free tier** – key at https://aistudio.google.com/apikey (no card)

## 1. Run the backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate      Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env        # Mac/Linux: cp .env.example .env   (then paste a free key, optional)
```

## 2. Crawl the FULL KJSIT site (do this once, on your own computer)
```bash
python scripts/crawl.py --max-pages 800
```
This walks kjsit.somaiya.edu.in and the PDF host kjsit-files.somaiya.edu.in (robots.txt respected, 0.6 s delay)
and writes `data/pages.jsonl`. The app loads it automatically and it overrides the small starter data in
`data/seed/seed_pages.json`. Re-run any time to refresh. Check the **pages** count in the sidebar afterwards.

## 3. Start
```bash
# terminal 1 (backend)
uvicorn app.main:app --port 8000

# terminal 2 (frontend, dev mode with hot reload)
cd ../frontend
npm install
npm run dev          # open http://localhost:5173
```
Or build once (`npm run build`) and open http://localhost:8000 — the backend serves the UI itself.

## Tests
```bash
cd backend && python -m pytest -q tests
```

## Honest limitations
- The starter data is only ~10 pages, so before you crawl, many real questions will correctly get "I don't know".
- The refusal thresholds (`MIN_COVERAGE`, `MIN_BM25`, `MAX_UNSEEN` in `.env`) were tuned on the 20 cases in
  `backend/tests/eval_cases.json`. After crawling the full site, **re-run the Proof tab and add your own questions**.
- Keyword retrieval can miss paraphrases ("fees" vs "tuition"). Add aliases in `app/retrieval.py` (`ALIASES`).
- Pages rendered purely by JavaScript (some notices / merit lists) may not crawl; the data can also go stale.
- Always verify fees, dates and cut-offs with the institute.

## Project documentation
| Document | What it holds |
|---|---|
| [docs/WRITEUP.md](docs/WRITEUP.md) | The problem, the approach, what failed, and how it was measured |
| [docs/TEST_RESULTS.md](docs/TEST_RESULTS.md) | 25 fresh questions with the agent's right and wrong answers recorded |
| [docs/RESPONSIBLE_USE.md](docs/RESPONSIBLE_USE.md) | No personal data in prompts, sources cited, human approval before publishing |
| [docs/PUBLISH_CHECKLIST.md](docs/PUBLISH_CHECKLIST.md) | Sign-off checklist to complete before sharing publicly |
| [docs/VIDEO_SCRIPT.md](docs/VIDEO_SCRIPT.md) | Script and shot list for the two-minute screen recording |

**Screen recording (2 min):** _paste your YouTube/Drive link here_

> Unofficial student project, not affiliated with K J Somaiya Institute of Technology. Measured accuracy on a small fresh test set was 17/25 (68%); see the test results before relying on any answer.

Re-run the fresh test any time: `cd backend && python scripts/run_heldout.py`
