Run via Claude Fable 5.2 at default effort.

One refactoring commit, "Add history_selector_modal_select", was pulled out of "Test copying datasets from the Datasets list" and placed immediately before it; the rest of the branch is unchanged.

The branch is now 11 commits, `395f2e4ecab..51b9ad583eb` (was 10, old head `17f60712e4d`). The tree is identical to the old head: `git diff 17f60712e4d 51b9ad583eb` is empty. Nothing was pushed.

## The refactoring commit

`b771d138d20` **Add history_selector_modal_select** changes `lib/galaxy/selenium/navigates_galaxy.py` and `lib/galaxy_test/selenium/upload_activity_helpers.py`.

On `dev`, `history_panel_switch_to` and `UploadContext.select_target_history` each clicked a history in the history selector modal and then waited for the modal to close, with the same two lines. The commit moves those lines into `NavigatesGalaxy.history_selector_modal_select` and has both call it. Behavior is unchanged, and the helper has two callers from the start.

This was worth its own commit where the others below were not:

- It touches a second file and an unrelated feature (the upload activity), which the copy test's commit message didn't mention.
- It stands alone: it needs nothing else from the branch and applies to `dev` as is.
- It is a pure extraction, so a reviewer can check it without reading a test.

## Placement

The commit sits immediately before the copy test, not at the start of the branch. The first seven commits keep their shas, so they still match `selenium_dataset_actions_alt_original_scope` and their counterparts on `galaxy_ui_driver`. It also stays inside the Datasets list group, the only page group that uses it, so the groups still split into PRs by page.

## Rewritten commits

| Old | New | Change |
|---|---|---|
| | `b771d138d20` Add history_selector_modal_select | new |
| `a314d0d7a0f` Test copying datasets from the Datasets list | `08d05040e9f` | Lost the extraction. Its message now says the history is picked with `history_selector_modal_select`. |
| `17f60712e4d` Test the Datasets list's history link | `51b9ad583eb` | New parent only. |

Each of the three parses as Python in the files it touches. No browser tests were run, since the tree didn't change. The branch's changed client files were touched for Vite.

## Candidates left in their test commits

- **`_click_and_assert_success_alert` split** (`test_dataset.py`, in `8c5a78b7327`). Seven lines in one test class. The split exists only so the new datatype test can assert on the alert after clicking Save through `edit_dataset_datatype`, and alone it would add a helper with no direct caller. It is not a pure extraction either: existing callers now wait for the alert's text instead of its visibility.
- **`navigate_to_dataset_error`** (in `e09679780b6`). An inline CSS selector becomes `components.dataset_error.tab`. Three lines, and it depends on the `dataset_error` component that commit adds for its own test.
- **`SwitchToHistoryLink.vue` span wrap** (in `4100ac2b883`). A DOM hook for the new `datasets.history_name` selector, not a refactoring.
- **Related-filter tests using `history_panel_item_show_related`** (in `8098d12d04f`). Two call sites switch to a one-line helper, in the test method the commit extends.

These match the earlier round's conclusions ([earlier_drafts/1/baseline_refactor.md](earlier_drafts/1/baseline_refactor.md)). Splitting them would also change the first seven commits, which are meant to keep mirroring the standing branch.
