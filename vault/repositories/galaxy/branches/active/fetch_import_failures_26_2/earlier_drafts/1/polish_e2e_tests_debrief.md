Run via Opus 5.6 at inherited effort.

# Polish E2E tests debrief

The browser tests of failed imports now share one assertion built on new DOM markers, wait for the sample sheet grid instead of sleeping, and take screenshots that show the result.

Commit: `3f479240fa8`, on top of `d1987e4605b`.

## Changes

- **DOM:** `FetchFailures.vue` marks each listed failure with `data-description="fetch failure"` and its `data-hid`. The separate marker on the landing page's alert is gone, as the list inside it has its own.
- **Selectors:** `fetch_failures` in `navigation.yml` replaces one selector each in `data_landing` and `rule_builder`. `data_landing.execute_disabled` replaces reading `aria-disabled` in the test.
- **Shared assertion:** `assert_fetch_failures` in `framework.py` is used by the two data landing tests and the rule builder test. It checks the number of failures, and the name and reason of each by its number in the history. Before, the tests searched the text of the whole message. It also waits until the history shows those datasets as failed.
- **Sleep removed:** the sample sheet helper waits for the grid's second row.
- **Grid editing:** the sample sheet test uses `ag_grid_edit_cell`, like the landing page tests. For that, the sample sheet's `grid_cell` and `grid_cell_input` selectors are now `cell` and `cell_input`. Two existing ChIP-seq tests use them too and were updated. Rows are still counted from 0 there, but from 2 on the landing page.
- **Test data:** `UNAVAILABLE_URL` in `galaxy_test/base/constants.py` is used by the browser tests and the API test. The landing tests use the populator's `base64_url_for_string` instead of their own copy.
- **Screenshots:** the **Import** button's tooltip covered part of the message on the landing page, and the history still showed some failed items as running. Both are fixed.

## Results

- **Playwright:** 9 passed in one run, none run again. It ran just before the commit, on the same files:
  - all four tests in `test_data_landing.py`
  - `test_rules_failed_download_reported`
  - `test_collection_input_sample_sheet_selected_while_importing` and `test_collection_input_sample_sheet_dropped_when_download_fails`, for the first time since the last client change
  - the two ChIP-seq tests
- **API test** `test_fetch_reports_failed_downloads_on_items`: passes.
- **Vitest:** FetchLanding and RuleCollectionBuilder pass (14 tests).
- `vue-tsc`, eslint, ruff and black: no errors.

## Not done

- Selenium wasn't run, only Playwright. mypy wasn't run.
- In the screenshot of the sheet that is still importing, the history can be empty, as it hasn't refreshed yet. Waiting for it would use up the time in which the workflow must be submitted.
- `collection_sheet` in `navigation.yml` still has the name `grid_cell`. It isn't edited in any test.
- The constant also changes the API test, so it belongs in the "Baseline tests" commit if the history is rewritten.
