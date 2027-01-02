Run via Claude Opus 5.6 at medium effort.

I read the browser tests again and changed nothing, as the [first round](earlier_drafts/1/polish_e2e_tests_debrief.md) had already polished them.

## What I checked

- **Selectors:** both tests in `test_sample_sheet_tables.py` only use names from `navigation.yml`.
- **Waits:** there are no sleeps. The check of the cells retries while the sheet loads, and the import waits as long as for a job.
- **Shared code:** `workflow_run_open_sample_sheet_source` opens the form, here and in `test_workflow_run.py`.
- **Screenshots:** there are three: the refused table, the sheet without a header row and the sheet from a dataset.
- **The added scope:** it concerns how text and Excel files are split. Unit tests cover that faster and in more variants, so it needs no browser test.

## Left as it is

`dataset_selection` and `collection_selection` in `navigation.yml` have the same selector. Two names make the tests easier to read.

## Checks

I didn't run the browser tests in this round, as I didn't change them. The coordinator reported that they passed with Playwright and Selenium before it. The parser and the client's table functions were simplified after that, in `4d8143b57af` and `435f5d5a563`.
