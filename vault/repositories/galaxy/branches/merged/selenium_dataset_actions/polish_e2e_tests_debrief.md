Run via Claude Fable 5.2 at default effort.

# E2E test polish: selenium_dataset_actions

Five of the ten tests changed: the Error tab and the row checkbox got purpose-built selectors, the Datasets list tests share retried row assertions and wait for the reload overlay before their screenshots, and the history link test no longer uses a helper from another commit.

The branch is still ten commits, one test each, now `e09679780b6..0478dda7f16` on `395f2e4ecab` (was head `f5ab7c38eae`). Nothing was pushed.

## Changed, by commit

- **Error report** (`e09679780b6`): the Error tab in `DatasetView.vue` gets the class `dataset-error-tab`, like the Edit tab's `dataset-edit-tab`. `dataset_error.tab` is now `.dataset-error-tab > a.nav-link` instead of matching the tab's title text.
- **Datasets list** (`49634b56753`):
  - `datasets.rows` is now `tbody tr[id^="g-table-row-"]`, so it can't count GTable's empty-state row. The invocations selector does the same.
  - The test's inner retried `assert_rows` becomes the class method `_assert_rows`, so the later tests can use it.
- **Delete Selected** (`12c3fb34f21`):
  - `datasets.row_select` is now `[data-test-id="g-table-row-${index}-dataset-table-select-label"]`, the hook `GCheckbox` renders for tests and the invocations list already uses, instead of a class chain into GTable.
  - New selector `datasets.loading_overlay`. The test waits for it to go, then takes a new `datasets_list_row_deleted` screenshot. Without the wait the screenshot caught the overlay's spinner fading out.
  - Row reads go through `_assert_row_names`, retried like `_assert_rows`.
- **Copy Selected** (`ca689b90667`): row reads go through `_assert_rows`, and the test waits for the overlay to go before its screenshot, which also showed the spinner.
- **History link** (`0478dda7f16`):
  - The filter check is now `self.components.history_panel.search.wait_for_value() == "hid:1"`, which exists on `dev`. It used `history_panel_filter_text`, which the Show Related Items commit adds, so the two commits could not have gone into separate PRs.
  - The row read goes through `_assert_row_names`.

The other five commits are unchanged: change datatype, convert datatype, Copy Link, Show Related Items and tool logs.

## Not acted on

- **`datasets.selected_row` stays on `.g-table-row-selected`.** GTable sets and styles that class itself, and `dev`'s library folder selector (`selected_dataset_row`) relies on it the same way. A new `data-selected` attribute on GTable rows would say nothing the class doesn't.
- **`conversion_dropdown` and `conversion_option` stay under `#target_type-container`.** That id comes from the form input's name, and the existing `datatype_dropdown` and `dbkey_dropdown` are built the same way. `data-option-value` is an attribute `FormSelect.vue` already renders for this purpose.
- **Screenshots for Copy Link, tool logs and the related filter.** The earlier round left these out because other tests already screenshot the history item and Dataset Details (`dataset_details_ok` is in the same file as the tool logs test). I agree.
- **`datasets_list_rows` still reads three cells per row.** Every read now sits inside a retried assertion, so a read that straddles a reload is retried instead of failing. Making the read itself atomic would need a JavaScript call, which no other list helper uses.
- **`history_panel_filter_text` stays** in the Show Related Items commit, where its one remaining caller is.
- **`dataset_view.edit_tab`, `details_tab` and `visualize_tab` still match on title text.** They are `dev` selectors this branch doesn't touch.
- **Commit messages were not reworded.** The Delete Selected message lists its selectors and doesn't name `loading_overlay`.
- **The "delete 1 datasets" wording** in the confirmation dialog, already noted in the re-scope debrief.
- **Sleeps.** There are none on the branch.

## Details

### Runs on the final head `0478dda7f16` (Playwright, headless, one at a time)

| Target | Result |
|---|---|
| `lib/galaxy_test/selenium/test_datasets_list.py` (4) | 4 passed, 115s |
| `test/integration_selenium/test_dataset_error_report.py` (own Galaxy on :8190, Vite :5280) | 1 passed, 53s |

The other five tests were not rerun: their code, selectors and helpers are unchanged from the test-challenge round's passing runs.

The integration test opens the error page from the bug icon and doesn't click the Error tab. The one test that does, `test_galaxy_wizard.py`, is skipped without agents configured. So before the final run I ran the integration test once with a temporary `dataset_error.tab.wait_for_visible()` line: it passed, which shows the new class reaches the page and the selector matches. The line is not on the branch.

The `datasets_list_row_deleted` screenshot from the final run shows one row, no spinner and the "Deleted 1 dataset." toast.

Client: `DatasetView.test.js` under the pinned node, 32 passed and 1 skipped. `eslint` passes on `DatasetView.vue`; `prettier --check` passes on it and `navigation.yml`. No file under `client/packages/ui` was changed.

`ruff`, `black --check` and `isort --check` pass on `test_datasets_list.py`.

### History

Each change went in as a `--fixup` commit and was autosquashed onto `395f2e4ecab`. The overlay selector conflicted with the Copy Selected commit's neighboring line in `navigation.yml`; I resolved it by hand, and the tree after the rebase is identical to the tree before it. The branch's client files were touched after each rebase. Selenium was not run.
