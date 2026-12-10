# KJSIT Campus FAQ Agent: Write-up

> Unofficial student project. Not affiliated with or endorsed by K J Somaiya Institute of Technology or Somaiya Vidyavihar. Always verify fees, dates and cut-offs with the institute.

## 1. The problem

Students and applicants ask the same questions again and again: library timings, programmes offered, exam cell contacts, admission details. A general chatbot can answer these fluently, but it can also invent a fee, a date or a phone number and sound just as confident. For a campus assistant, a wrong answer is worse than no answer.

The goal was an assistant that:

- answers only from official KJSIT pages and PDFs,
- shows where each answer came from,
- says "I don't know" when the information is not in its sources.

What the project is meant to prove: **grounding** (answers come from sources), **retrieval** (the right passage is found) and **refusal behaviour** (it declines when it should).

## 2. The approach

The system is a retrieval-augmented generation (RAG) pipeline with a refusal gate in front of it.

1. **Knowledge base.** Pages and PDFs from kjsit.somaiya.edu.in are collected, cleaned and split into short passages. Each passage keeps its source URL and is tagged with a department (Admissions, Library, Examination and so on).
2. **Retrieval.** A keyword search (BM25) finds the passages that best match the question. A small alias table lets abbreviations such as "AI" or "EXTC" match the full names used on the site.
3. **Refusal gate.** Before any answer is written, three checks run. (a) Does the question use words that appear nowhere in the knowledge base? (b) Does the best passage contain enough of the question's important words? (c) Is the match score high enough? If any check fails, the reply is "I don't know".
4. **Grounded generation.** A free-tier language model (Groq or Gemini) may use only the retrieved passages and must cite them as [1], [2]. If it replies `I_DONT_KNOW`, or gives no citation, the answer is replaced by a refusal. With no API key the app runs in an offline mode that returns the best matching sentences word for word.
5. **Transparency.** The interface shows the sources, the match scores, and the reason for every refusal.

No paid services are used anywhere.

## 3. What failed

These are real problems found while building and testing, not hypothetical risks.

| # | What went wrong | Cause | What I did |
|---|---|---|---|
| 1 | The first test run failed 3 of 20 cases: two answerable questions were refused and "What is the cutoff of IIT Bombay?" was answered. | Coverage thresholds were too strict for short questions, and the word "IIT Bombay" really does appear in the data (in a certificate-courses sentence). | Added abbreviation aliases, ignored filler words like "taught" and "offer", and added the "unknown terms" gate. The 20 cases then passed. |
| 2 | Offline answers cut "8:00 a.m." in half. | The sentence splitter treated the full stop in "a.m." as the end of a sentence. | Added exceptions for a.m., p.m., Dr., Mr. and Shri. |
| 3 | "timings" and "timing" did not match each other. | The word-stemmer only trimmed one suffix. | Made the stemmer repeat until stable. |
| 4 | Pages for placements and the first-year admission fees could not be fetched while building the starter data. | The fetch tool only allowed some URLs. | The starter dataset is small (10 pages). The crawler in `backend/scripts/crawl.py` is meant to be run on your own computer to get the full site. |
| 5 | **Fresh test (25 questions, see below): 4 answerable questions were wrongly refused, and 1 out-of-scope question was answered.** | See section 4. These are open problems, not fixed ones. | Documented honestly. Suggested fixes are listed in section 5. |

The tuning in rows 1 to 3 was done against the original 20 test cases, so the 20/20 score on that set says little about quality. That is why a second, fresh set was written.

## 4. How it was measured

Two test sets were used.

**Set A, the tuning set (20 questions).** `backend/tests/eval_cases.json`. 10 answerable, 10 must-refuse. Score: 20/20. Because the thresholds were adjusted until this set passed, this is a sanity check and not a fair measure.

**Set B, the fresh set (25 questions).** `backend/tests/heldout_questions.json`. It was written after the tuning and not used to tune anything. 12 questions are answerable from the starter data, and 13 are not (the information is missing, it is about another college, or it is off topic). Every answer was read by a person and marked right or wrong. Full record: `docs/TEST_RESULTS.md`.

| Result on Set B (offline mode, 10-page starter data) | Count |
|---|---|
| Answerable, answered correctly | 5 of 12 |
| Answerable, answered with the wrong or missing fact | 3 of 12 |
| Answerable, wrongly refused ("I don't know" when the data had it) | 4 of 12 |
| Must-refuse, correctly refused | 12 of 13 |
| Must-refuse, wrongly answered | 1 of 13 |
| **Overall correct** | **17 of 25 (68%)** |

What this shows:

- **Refusal works well.** 12 of 13 questions that should be refused were refused, including off-topic, other-college and prompt-injection questions.
- **Retrieval and answering are weaker.** Only 5 of 12 answerable questions were fully right. The system leans towards saying "I don't know", which is the safer mistake but still a mistake.
- **One bad failure.** "Who is the principal of IIT Bombay?" was answered with unrelated sentences that carried citations. Citations alone do not prove an answer is relevant.

Limits of this measurement:

- The 25 questions were written by the same person (and assistant) who built the system, so they are not independent. Add your own questions.
- The test ran on the 10-page starter data and in offline mode only. The Groq and Gemini modes, and the full crawled site, were not measured.
- 25 questions is a small sample. Treat the percentages as rough.

## 5. What I would do next

1. Run the crawler to get the full site, then re-run `python scripts/run_heldout.py` and re-judge the answers.
2. Add synonyms to the alias table: "founded" to "established", "open" to "timings", "weekdays" to "Monday to Friday", "email" to "mail".
3. Treat very short questions differently, so "Is KJSIT autonomous?" is not refused for having only one important word.
4. Require named entities in the question (for example "IIT Bombay", "VESIT") to appear in the same passage as the answer. This should fix the IIT Bombay failure.
5. Fix the sentence splitter for "Dr. Name", which currently cuts the exam cell phone number off the answer.
6. Add a check that compares the answer against the passage, for example by asking the model to confirm it, so that a relevant-looking citation is not enough.
7. Measure the Groq and Gemini modes on the same 25 questions.
