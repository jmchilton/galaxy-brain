Run via Claude Fable 5.2 at default effort.

# Test challenges: selenium_dataset_actions

One of the ten tests changed; the other nine stand. The branch is still ten commits, one test each, now `120df72f9aa..f5ab7c38eae` on `395f2e4ecab` (was head `3f007942fc0`). Only the last commit's hash changed. Nothing was pushed.

All ten tests pass under Playwright.

## Changed

- **History link test** (`test_datasets_list_history_link`, commit `f5ab7c38eae`): it now also asserts the history panel's search box reads `hid:1` after the click. The test's comment said the panel was narrowed "by a filter on its hid", but only checked that the sibling dataset was hidden. A regression that hid the sibling without showing the filter would leave the user with no way to clear it, and would have passed.

## Not acted on

- **The Datasets list's per-row action menu has no test.** Each row offers Copy to current history, Show in history, Delete and Purge (`useDatasetTableActions.ts`). The re-scope covered the bulk buttons and the history link, which exercise the same API calls for copy, delete and show. Purge is the only one with no equivalent on the branch. Adding it is a scope change and needs new selectors for GTable's action menu, so it is left for John to decide.
- **Sorting, pagination, column toggles, select-all and tag edits on the Datasets list.** The scope evaluation ranked these low, and `DatasetList.test.ts` covers tags, paging and the deleted filter. I agree.
- **Cancelling the Delete Selected dialog.** The dialog is the shared `confirm` composable; a cancel test would test that, not this page.
- **Error report variants** (anonymous user, failed send). `test/integration/test_error_report.py` and `test/unit/app/tools/test_error_reporting.py` cover them at cheaper layers. The earlier round reached the same view.
- **Exact alert text in the change-datatype test** (`"Changed the type to bed."`). It is brittle to rewording, but it is the only check that the alert names the new type, so it stays.
- **"Fails without the change"** was reasoned, not run. Each test depends on existing `dev` behavior, and would fail at its selectors only if the branch's ids, classes and span were removed.

## For the E2E polish step

- `datasets.row_select` is a class chain into GTable (`.g-table-select-column .g-checkbox`), and `selected_row` relies on `.g-table-row-selected`. Neither is an id or `data-description`.
- `edit_dataset_attributes.conversion_dropdown` and `conversion_option` reach into the multiselect through `#target_type-container`.
- `dataset_error.tab` is the old title-attribute selector, moved into `navigation.yml` unchanged.
- The delete test's only screenshot is taken before the delete (`datasets_list_row_selected`); there is none of the list afterwards. Copy Link, tool logs and the related filter have none.
- `datasets_list_rows` reads three cells per row with a separate wait each. That is fine for these small lists, but it is not atomic across a reload; the tests gate on row 1 appearing or going before they read.
- The tests in `test_datasets_list.py` each call `self.register(self._get_random_email())` instead of setting `ensure_registered`. This is deliberate, so the list holds only the test's datasets even when a fixed test user is configured.
- The bulk delete confirmation reads "delete 1 datasets" for a single row (a client wording bug, already noted in the re-scope debrief).

## Details

### Runs (Playwright, headless, one at a time)

| Target | Head | Result |
|---|---|---|
| `test_datasets_list.py` (4), `test_history_related_filter.py` (2), `test_history_dataset_state.py::test_dataset_details_tool_logs`, `test_dataset.py`: `_copy_link`, `_change_datatype`, `_convert_datatype` | `3f007942fc0` | 10 passed, 325s |
| `test_datasets_list.py::test_datasets_list_history_link`, edited | working tree | 1 passed, 35s |
| `test_datasets_list.py::test_datasets_list_history_link` | `f5ab7c38eae` (final) | 1 passed, 35s |
| `test/integration_selenium/test_dataset_error_report.py` (own Galaxy on :8190, Vite :5280) | `f5ab7c38eae` (final) | 1 passed, 53s |

The first row ran before the change; the autosquash changed only `test_datasets_list.py`, so those results still hold for the other nine. Selenium was not run.

`ruff`, `black --check` and `isort --check` pass on `test_datasets_list.py`.

### Per-test review

| Test | Verdict |
|---|---|
| `test_report_error_from_history_item` | Right layer: it needs SMTP config. Setup through `run_detect_errors`, mock email through `ConfiguresMockEmails`. Asserts the error page's tool id, exit-code message and stderr, the sent result, and the email's exact recipients and subject plus message and stderr in the body. Sound. |
| `test_history_dataset_change_datatype` | Asserts the alert, the extension over the API, and the reopened dropdown. Sound. |
| `test_history_dataset_convert_datatype` | Asserts the success alert, then the new dataset's extension and converted content over the API. Sound. |
| `test_history_dataset_copy_link` | Asserts the download href and that the clipboard holds its absolute form. Sound. |
| `test_datasets_list_spans_histories` | Asserts order, the history column, search and the no-match alert. The retry on the row read is needed: a search unmounts the table while it loads. |
| Related filter toggle (in `test_history_related_filter`) | Asserts the unrelated item returns and the filter text empties, then restores the filter for the rest of the test. Sound. |
| `test_dataset_details_tool_logs` | Exact stdout and stderr of `job_properties`. Sound. |
| `test_datasets_list_delete_selected` | Asserts the row goes, the bulk button goes, and over the API that the selected dataset is deleted and the other is not. The second check guards against deleting more than was selected. Sound. |
| `test_datasets_list_copy_selected` | Asserts both rows show, the selection clears, and over the API that the target holds the copy with its content and the source still has one item. Sound. |
| `test_datasets_list_history_link` | Asserts the linked history was not current before the click, then becomes current, shows hid 1 alone, and now shows the `hid:1` filter. |

All ten use populators for setup, `@selenium_test`, `@managed_history` where they work in the current history, selectors from `navigation.yml`, and no sleeps. There are no unit tests, mocks or API tests on the branch to challenge. Repeated UI sequences are already helpers in `NavigatesGalaxy`.

The unretried row reads in the delete, copy and history-link tests are safe: the table only mounts once the first load finishes, and delete and copy reload under an overlay that keeps it mounted.
