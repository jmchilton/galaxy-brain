Run via Claude Fable 5.2 at default effort.

# E2E test polish: selenium_dataset_actions

Six of the seven tests got tighter selectors or simpler waits: two history-item buttons and the history link's name got classes, the Datatypes tests share one alert helper, and one unused selector was dropped.

The branch is still seven commits, one test each, now `67a850a5e9a..fa639bb100c` on `395f2e4ecab` (was head `ecd53927b08`). Nothing was pushed.

## Changed, by commit

- **Error report** (`67a850a5e9a`):
  - The bug icon in `DatasetActions.vue` gets the class `error-btn`, like its neighbors `info-btn` and `highlight-btn`. `history_panel.item.error_button` is now `${_} .error-btn` instead of `.dataset-actions a[href*="/error"]`.
  - `dataset_error.job_messages` now has a caller: the test asserts the page shows `Exit code 6 (Bad input dataset)`.
  - `dataset_error.job_stderr` is removed. `detect_errors` produces no job-runner stderr, so nothing on this branch can use it.
- **Change datatype** (`258d05d67b2`):
  - `_click_and_assert_success_alert` in `test_dataset.py` is split. The new `_assert_success_alert()` waits for the alert, asserts it is a success and returns its text; the click helper calls it.
  - The test now reads `assert self._assert_success_alert() == "Changed the type to bed."`. The `_wait_on` wrapper is gone: the alert only renders once the response sets its text, so there is no earlier text to wait past.
- **Convert datatype** (`7e6fa3fb46c`): uses `_assert_success_alert()` instead of repeating its two lines.
- **Copy Link** (`2e7c5aa2100`): the button gets the class `copy-link-btn`; `copy_link_button` is now `${_} .copy-link-btn` instead of `[aria-label="Copy Link"]`.
- **Datasets list** (`18cf2d0af93`):
  - `SwitchToHistoryLink.vue` wraps the history's name in `<span class="history-link-name">`. The link's tooltip is a child of the link, so no selector could read the name alone before.
  - New selector `datasets.history_name`; `datasets_list_rows` reads it and no longer splits cell text on newlines.
  - `datasets.search_input` is now `.dataset-list-header [data-description="filter text input"]`, the attribute `DelayedInput` already carries and the tools list selector uses, instead of matching the placeholder text.
- **Tool logs** (`fa639bb100c`): `wait_for_text()` replaces `.wait_for_visible().text.strip()`. Both backends already strip the text.

The related-filter commit (`4bbcc5a64f5`) is unchanged.

## Not acted on

- **Screenshots.** No test gained one. The error report, both Datatypes tests and the Datasets list already capture them. Copy Link, tool logs and the related filter exercise the history item and Dataset Details, which other tests already screenshot.
- **Sleeps.** There are none on the branch.
- **`client/src/utils/navigation/schema.ts`.** It is not updated for the new selectors. It is already far behind `navigation.yml` on `dev` (its `edit_dataset_attributes` lists two selectors, neither of which is in `navigation.yml`), so this branch doesn't regenerate it.
- **`data-description` on the new buttons.** I used classes because every other button in that group is selected by a `-btn` class.

## Details

### Runs on the final head `fa639bb100c` (Playwright, headless, one at a time)

| Target | Result |
|---|---|
| `test_dataset.py`: `test_history_dataset_copy_link`, `_change_datatype`, `_convert_datatype`, `_rename`, `_assign_interval_columns` | 5 passed |
| `test_datasets_list.py` | 1 passed |
| `test_history_related_filter.py` | 2 passed |
| `test_history_dataset_state.py::test_dataset_details_tool_logs` | 1 passed |
| `test/integration_selenium/test_dataset_error_report.py` (own Galaxy on :8190, Vite :5280) | 1 passed, 53s |

The first four rows were one `.venv/galaxy_e2e.sh run` of 9 tests, 304s. `_rename` and `_assign_interval_columns` are existing tests that call the split `_click_and_assert_success_alert`. Two more existing callers, `test_history_dataset_update_annotation_and_info` and `test_history_dataset_auto_detect_metadata`, passed in a second run (2 passed, 71s). The last caller, `test_history_dataset_auto_detect_datatype`, was not run; it already fails locally on this base.

Client unit tests under the pinned node: `SwitchToHistoryLink.test.ts`, `DatasetList.test.ts` and `WorkflowAnnotation.test.ts`, 16 passed.

`ruff`, `black --check` and `isort --check` pass on the branch's Python files. `eslint` and `prettier --check` pass on `SwitchToHistoryLink.vue`, `DatasetActions.vue` and `navigation.yml`.

Only Playwright was run; Selenium was not.
