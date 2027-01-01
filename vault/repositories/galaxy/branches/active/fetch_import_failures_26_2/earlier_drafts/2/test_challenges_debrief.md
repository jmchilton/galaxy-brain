Run via Opus 5.6 at inherited effort.

# Test challenges debrief, second round

Commits on top of `27dd23e3a2b`: `ceb5e3fc52c` and `5374bc805d0`. Only tests changed. Nothing in the client or server code needed fixing.

## Editable links in the sample sheet

- **The tests ignored whether a cell can be edited.** The unit tests' stand-in for the grid changed read-only cells too, so a test of an edited link could pass although the sheet doesn't allow the edit. It now refuses, as the grid does.
- **Dropped:** "fetches a corrected link, without spaces". `test_collection_input_sample_sheet_corrected_after_failed_download` already corrects a link, and now pastes it with a leading space. Galaxy refuses such a link (read), so the import only succeeds if the space is removed.
- **Split:** the test for emptied links. Required links: the old one stays, with the exact message. The optional second link: the request now has to contain an unpaired file. Before, the test only looked at the row.
- **Extended:** the downloaded spreadsheet is checked for an edited identifier too. The commit promises that, and nothing tested it.
- **Kept as unit tests:** both of the above. Downloading and reading a spreadsheet in the browser tests isn't worth it for what is sent in one request.

## The rest of the branch

- **Dropped:** SampleSheetWizard, "stops asking for a running job once the form is gone". The test before it checks the same cleanup; it fails if the cleanup is removed.
- **Extended:** the API test `test_fetch_reports_failed_downloads_on_items`. If the response names nothing, the forms ask for items created since the job (`create_time-ge`). Only a mock that ignores this filter had covered that. The real API returns all three unlinked items. This is existing behaviour, so it belongs in the "Baseline tests" commit if the history is rewritten.
- The other tests stay as they are, for the reasons in the [first round](../1/test_challenges_debrief.md).

## Results

- **Vitest:** the two changed files pass (41 tests).
- **Playwright:** the changed test passes.
- **API:** the changed test passes.
- `vue-tsc`, eslint, ruff and black: no errors.
- **Without the implementation:** with the grid as it was before `27dd23e3a2b`, all five cases for editable links fail, each at its own assertion.

## Not checked

- Selenium; only Playwright was run.
- The browser test wasn't run with the removal of spaces taken out.
- No browser test edits a link of a paired sheet. The unit tests cover what is refused and what is sent.
- The API test doesn't check that the filter leaves out older items.
- Tests that weren't changed were read, not run.
