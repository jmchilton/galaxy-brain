Run via Claude Fable 5.2 at default effort.

No refactoring of the base branch was performed.

The branch stays at its seven one-test-per-commit commits (`395f2e4ecab..e6215fa4b66`). Four places change pre-existing code; none is large enough, or separable enough from its test, to read better as a commit applied first.

## Candidates considered

- **`_click_and_assert_success_alert` split** (`lib/galaxy_test/selenium/test_dataset.py`, in `0d90cf105d8`). The alert assertion moves into a new `_assert_success_alert`, which also returns the alert text. This is the nearest thing to a real refactoring: five existing callers keep their behavior, apart from waiting for the alert's text instead of its visibility and getting the text as the assertion message. It is seven lines, and the only reason for the split is the new datatype test, which clicks Save through `edit_dataset_datatype` and needs the text. Alone it would be a helper with no direct caller.
- **`navigate_to_dataset_error`** (`lib/galaxy/selenium/navigates_galaxy.py`, in `120df72f9aa`). The inline CSS selector becomes `components.dataset_error.tab`, with the same selector string moved into `navigation.yml`. Its one caller is `test_galaxy_wizard.py`. A three-line change that depends on the `dataset_error` component the same commit introduces for its own test.
- **`SwitchToHistoryLink.vue` span wrap** (in `c6a8c8641b6`). Not a refactoring: it adds a DOM hook (`.history-link-name`) so the Datasets list test can read the history name without the tooltip text. It belongs with the selector that uses it.
- **Related-filter tests using `history_panel_item_show_related`** (`test_history_related_filter.py`, in `85c04dd699a`). Two existing `highlight_button.wait_for_and_click()` calls switch to the new helper. A one-line helper and two call sites, in the same test method the commit extends.

## Why not split them out

Each change is a few lines and is motivated only by the test in its own commit, so a reviewer reading commit by commit sees the reason next to the change. Pulled forward, they would make three or four refactor commits of three to eight lines each, with the first one adding an uncalled helper.

The commits also mirror commits on the `galaxy_ui_driver` standing branch, which will drop them once this lands. Moving hunks into new commits would change each affected commit's patch, so they would no longer match their counterparts there.
