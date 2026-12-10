# Publish checklist (human approval)

Complete this before making the repository public, posting a link, or sharing the video. The approver is the repository owner.

**Approver:** ____________________  **Date:** ____________

## Privacy
- [ ] No `.env` file, API key or password is in the repository. (Run `git log -p | findstr /i "api_key"` on Windows, or `git log -p | grep -i api_key` on Mac/Linux, and check nothing real shows up.)
- [ ] `backend/data/pages.jsonl` was read through and contains no personal data (no student details, no private phone numbers, no individual staff pages unless approved).
- [ ] No personal data appears in screenshots, the screen recording or the test questions.

## Content
- [ ] README and `docs/WRITEUP.md` say this is an unofficial student project.
- [ ] `docs/TEST_RESULTS.md` matches the latest run, including the wrong answers.
- [ ] Numbers in the write-up and in the video match `docs/TEST_RESULTS.md`.
- [ ] The video does not claim the agent is always right.

## Technical
- [ ] `python -m pytest -q tests` passes.
- [ ] The app starts and one answered question and one refused question work.
- [ ] Sources open the correct official pages.

## Approval
- [ ] I have read the changes and approve publishing them.

Signed: ____________________
