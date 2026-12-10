## What changed
<!-- one or two sentences -->

## Why
<!-- the problem this fixes or the feature it adds -->

## Checks (the owner ticks these before merging)
- [ ] Tests pass: `cd backend && python -m pytest -q tests`
- [ ] I re-ran `python scripts/run_heldout.py` and updated `docs/TEST_RESULTS.md` if results changed
- [ ] No API keys, `.env` files or personal data are included
- [ ] If crawled data changed, I read the `git diff` of `backend/data/pages.jsonl`
- [ ] A human other than the author reviewed and approved this
