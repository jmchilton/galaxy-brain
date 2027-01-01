Run via opus at high effort.

# Test challenges debrief

An E2E test now imports a workbook with a `SHA256` column in the browser. It passes with Selenium. The unit tests stay, with two small changes. Head `cd89d274d68`, still 5 commits in the same order.

## Changes

| Commit | Change |
| --- | --- |
| Baseline tests | `test_one_checksum_column_is_enough_without_pairs_to_check` moved here from the last commit, because it passes without the refusal |
| Send SHA checksum columns | New `test_rules_workbook_with_sha256_column` in `lib/galaxy_test/selenium/test_uploads.py`, and two selectors in `navigation.yml` |
| Use the second checksum column | The test finds the grid's columns by title, not by position |

**The E2E test** uploads a CSV workbook on the `rules` page. It lists the same file twice, with the right checksum and a wrong one. The first dataset has to be green and the second red, so a checksum that is refused or ignored fails the test. It imports datasets, not a collection, so it doesn't need `collection_bad_checksum_25_1`. The file comes from the tests' own HTTP server. The test takes two screenshots: `rules_workbook_sha256_column` and `rules_workbook_sha256_column_imported`.

## Unit tests that stay

- **Rule builder:** `attemptCreate` is what the import wizard calls, and the tests check the request that is sent. The E2E test covers SHA-256 only. SHA-512 had its own bug, and blank cells aren't in the E2E test.
- **Sample sheet:** also checks the request. An E2E test isn't worth it here: a wrong checksum in a collection gives an empty green dataset on 25.1 until `collection_bad_checksum_25_1` is merged. The mock of AG Grid stays, because jsdom has no layout.
- **Refusal:** next to the other refusals of the parser.

## Checks

- E2E test: 1 passed, with Selenium and headless Chrome 159.
- Client: 8 checksum tests pass. With the two components of `release_25.1`, the 5 tests of the bugs fail at their own assertions and the 3 baseline tests pass.
- Python: 20 pass; 17 of the baseline commit pass with the old parser. The old parser accepts all three sheets of the refusal test.
- `vue-tsc`, ESLint, prettier, black, isort, ruff and mypy pass.

The E2E test wasn't run without the fix. There the server refuses the request, so the test should stop at the first dataset.

## For later steps

- **Playwright wasn't run:** `release_25.1` has no Playwright backend.
- **Merging forward:** the line that uploads the workbook has to change from 26.0 on, because Playwright can't type into a file input. 26.2 and `dev` have `set_file_input` for it, and `dev` has `RuleImportContext.upload_workbook`. 26.0 and 26.1 need Playwright's `set_input_files`. 26.2 and `dev` also have `file_set_wizard` in `navigation.yml`; keep theirs.
- **Running the test:** don't set `GALAXY_TEST_EXTERNAL`, or the file comes from GitHub. The test then needs a built client. Chrome's sandbox doesn't start on this machine, so the run used a wrapper outside the repository that adds `--no-sandbox`.
