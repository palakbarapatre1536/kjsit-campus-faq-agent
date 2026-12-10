# Responsible use

This is an unofficial student project built on publicly available KJSIT web pages. It is not run by, or endorsed by, K J Somaiya Institute of Technology.

## 1. No personal data in prompts

- **What the app does:** it only sends the question you type, plus short passages from public KJSIT pages, to the language model. It has no login, no user profile and no field for names, ID numbers or marks.
- **What it does not do:** the backend does not store or log question text. (`uvicorn` logs request lines such as `POST /api/ask`, but not the body.)
- **A warning to users:** in Groq or Gemini mode, your question is sent to that company's servers. Do not type your name, roll number, phone number, email, marks, health details or anything else personal. The interface footer should keep saying that answers are only from public pages. Offline mode (no key) sends nothing outside your computer.
- **What goes into the knowledge base:** only public institutional pages. The starter data includes the exam cell's published contact details because the institute publishes them as official contacts.
- **Before a full crawl:** the crawler can also collect the faculty and staff directory pages, which list individual people. Remove them, or decide deliberately to keep them. The simplest way is to add `faculty-directory` and `staff-directory` to `SKIP_PARTS` in `backend/scripts/crawl.py` before running it.
- **Keys:** never commit `.env` or an API key. `.gitignore` already excludes `.env`. If a key is ever pushed by mistake, revoke it on the provider's site at once.

## 2. Sources are cited

- Every answer shows numbered citations such as [1]. Each number opens a panel with the exact passage, the page title, a link to the official page, and match scores.
- An answer with no citation is rejected by the code and replaced with "I don't know".
- **Known limit:** a citation shows where text came from, not that the text answers the question. The IIT Bombay failure in `docs/TEST_RESULTS.md` (question 20) is an example. Readers should open the source for anything important.

## 3. Human approval before anything is published

Nothing is published or deployed automatically. A person must approve each step:

1. **Data changes.** After running the crawler, a person reads `git diff` on `backend/data/pages.jsonl` and removes anything that should not be public (personal data, drafts, outdated notices) before committing.
2. **Code and data changes.** Changes go on a branch and into a pull request. The pull request template (`.github/pull_request_template.md`) holds a checklist that the owner must tick, and the owner merges it, not the author alone.
3. **Before sharing publicly** (a demo link, a post, a video), the owner goes through `docs/PUBLISH_CHECKLIST.md`.
4. **Answers are never sent on someone's behalf.** The agent only replies to the person asking. It does not email, post or edit anything.

## 4. Other points

- **Respect for the website:** the crawler follows `robots.txt`, waits between requests and only visits the two official hosts.
- **Accuracy:** the measured accuracy is 68% on a small fresh test (see `docs/TEST_RESULTS.md`). The agent is a helper for finding information, not an authority. Fees, dates, eligibility and cut-offs must be confirmed with the institute (info.tech@somaiya.edu, 022-44444408).
- **Honest labelling:** the interface and README say this is an unofficial student project.
