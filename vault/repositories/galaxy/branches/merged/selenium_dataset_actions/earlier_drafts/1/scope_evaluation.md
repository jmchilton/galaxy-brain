Run via Claude Fable 5.2 at default effort.

**Recommendation: a modest expansion.** The seven tests are the right set to extract together, and nothing dataset-related that belongs here was left on `galaxy_ui_driver`. Add one thing: cover what the Datasets list does with selected rows (Delete Selected, Copy Selected) and its history link, in the new `test_datasets_list.py`. That page has no other E2E coverage, and this branch already adds its selectors, helpers and a client change to its history link. Before the PR, also settle whether the two tests in `test_dataset.py` that fail locally on this base fail on `dev` CI too.

# Scope evaluation: selenium_dataset_actions

## Possible Decompositions

The branch is 282 added lines over 11 files, already one test per commit. Every commit touches `navigation.yml` and most touch `navigates_galaxy.py`, but in separate hunks, so any grouping below rebases cleanly in any order.

**Option A: one PR (as recorded).** All seven commits, in the current order.

**Option B: by page, three PRs.** No ordering constraint between them.

| PR | Commits | Contents |
|---|---|---|
| History item and Dataset Details | Copy Link, Show Related Items, tool stdout/stderr, change datatype, convert datatype | `DatasetActions.vue` class, `DatasetAttributes.vue` ids, `test_dataset.py`, `test_history_related_filter.py`, `test_history_dataset_state.py` |
| Datasets list | Datasets list | `SwitchToHistoryLink.vue` span, `datasets` selectors, three helpers, `test_datasets_list.py` |
| Error report | Error report | `EmailReportForm.vue` class, `DatasetActions.vue` class, `dataset_error` and `email_report` selectors, the integration test |

**Option C: by test suite, two PRs.** The error report commit alone, since it is the only one under `test/integration_selenium` and the only one needing server config; the other six together. Either can land first.

The change-datatype commit must stay ahead of the convert commit in whichever PR holds them: it introduces `_assert_success_alert`, which the convert test calls.

## Scopes considered

### 1. As implemented

Seven E2E tests of existing dataset UI on `dev`: error report from the bug icon, change datatype, convert datatype, Copy Link, the Datasets list (order, search, no match), Show Related Items toggling off, and tool stdout/stderr on Dataset Details. Client changes are two ids, three classes and one wrapping span.

| Pros | Cons |
|---|---|
| <ul><li>Matches John's decision and the standing branch's "dataset tests" group exactly.</li><li>Fully hardened; all seven pass under Playwright.</li><li>Dropping the seven matching commits from `galaxy_ui_driver` is mechanical.</li></ul> | <ul><li>The Datasets list is covered only as a read-only table; its actions stay untested.</li><li>Two neighbouring tests in a touched file fail locally and are left unexplained.</li></ul> |

### 2. Add the Datasets list's row actions (recommended)

One or two more tests in `test_datasets_list.py`: select rows and Delete Selected (confirm, list shrinks, dataset is deleted over the API), Copy Selected to another history, and click a row's history link to switch the current history.

| Pros | Cons |
|---|---|
| <ul><li>`DatasetList.vue` has no E2E coverage on `dev`; this branch adds the first, so the fixture, selectors and row reader are already here.</li><li>The branch edits `SwitchToHistoryLink.vue` for this page but never clicks the link.</li><li>The bulk buttons already have ids (`dataset-list-footer-bulk-delete-button`, `...-bulk-copy-button`); likely no further client change.</li><li>Unit tests cover tags, paging and the deleted filter, not bulk delete or copy.</li></ul> | <ul><li>New tests that are not on `galaxy_ui_driver`, so the branch stops being a pure extraction.</li><li>One more browser run on a memory-tight host.</li><li>Row checkboxes and the history picker modal may need new selectors.</li></ul> |

<details>
<summary>Details</summary>

`DatasetList.vue` offers: sort by name, history, extension or update time (server-side); search; column toggles; inline tag edits; row selection with select-all; Delete Selected behind a confirm dialog; Copy Selected through a history `SelectorModal`; pagination; and the history link in each row. The branch tests default order, search and the empty result.

Delete Selected and Copy Selected are the two that change data, so they are worth the most. The history link is cheap to add to the same test. Sort and column toggles are lower value; I would leave them.

`datasets_list_rows` already reads the table after a reload, and the fresh-user fixture keeps the list to known rows, so a delete test is mostly: select row 0, click the button, confirm, wait for one row.

New tests go in as their own commits after the Datasets list commit. They don't conflict with dropping the seven matching commits from the standing branch.

</details>

### 3. Settle the two failing tests in `test_dataset.py`

`test_history_dataset_display_text` and `test_history_dataset_auto_detect_datatype` failed locally on this base in the same run where the branch's tests passed. Find out whether they fail on `dev` CI; if they do and the cause is in the test or helper, fix it here.

| Pros | Cons |
|---|---|
| <ul><li>Same file, same class, same `_click_and_assert_success_alert` helper the branch splits.</li><li>The polish step couldn't run `auto_detect_datatype`, the one remaining caller of the split helper, for this reason.</li><li>A reviewer who runs the file locally will hit them.</li></ul> | <ul><li>May be a local environment issue, with nothing to fix.</li><li>If the cause is a client or server bug, the fix belongs on its own branch, possibly a release branch.</li></ul> |

<details>
<summary>Details</summary>

The debriefs record the failures but not their cause. I did not run tests. The fork CI run on the branch answers the first question for free: if both pass there, record that in the debrief and do nothing else. This is a check to make under any scope, more than a scope of its own.

</details>

### 4. Bring `edit_dataset_auto_detect_datatype` over

The one dataset commit left on the standing branch: a `NavigatesGalaxy` helper for the Datatypes tab's Auto-detect, with `test_history_dataset_auto_detect_datatype` switched to it.

| Pros | Cons |
|---|---|
| <ul><li>Would complete the set next to `edit_dataset_datatype` and `edit_dataset_convert`.</li></ul> | <ul><li>Its only other caller is gxui; the upstreaming plan sends it up with gxui.</li><li>As written it inlines the alert check, undoing the merged helper.</li><li>Adds no coverage.</li></ul> |

Agree with the record: leave it out. If it comes later, it should end in `_assert_success_alert()`, which this branch adds.

### 5. Other history-item buttons and the Permissions tab

Cover the rest of `DatasetActions.vue` and `DatasetAttributes.vue`: the Visualize button (a selector with no test caller), the bug icon on a `failed_metadata` dataset, and saving from the Permissions tab.

| Pros | Cons |
|---|---|
| <ul><li>Same two components the branch already touches.</li><li>`visualize_button` exists in `navigation.yml` with no caller.</li></ul> | <ul><li>Download, Dataset Details and Run Job Again are already tested elsewhere.</li><li>Permission roles are covered by `test_personal_information.py`.</li><li>Visualize leads into the visualization pages, a different area.</li><li>Unbounded: each item is a new flow, not a variation on one here.</li></ul> |

Not recommended for this branch.

### 6. Error report variants

Test the form's other paths: an anonymous user (login prompt), a failed send (the form stays, danger alert), and the same form on workflow invocation feedback.

| Pros | Cons |
|---|---|
| <ul><li>`email_report` selectors are written to serve both pages.</li></ul> | <ul><li>`test/integration/test_error_report.py` and `test/unit/app/tools/test_error_reporting.py` cover the report variants at cheaper layers.</li><li>Invocation feedback is a workflow test and belongs with the workflow group.</li><li>The test-challenge step already considered and declined these.</li></ul> |

Not recommended.

### 7. Contract: move the error report test out

Split the integration test into its own PR, leaving six framework tests here.

| Pros | Cons |
|---|---|
| <ul><li>It is the only test needing server config and the heaviest client change.</li></ul> | <ul><li>It is a dataset action reached from the same button group as Copy Link.</li><li>Nothing about it puts the other six at risk.</li></ul> |

No reason to contract; it is listed above as decomposition Option C.

## Where the reviews touched scope

- **Test challenges**: considered and declined a failed datatype change, a failed report send and an anonymous reporter (scope 6). Added the no-match search.
- **E2E polish**: left `schema.ts` un-regenerated because it is already far behind `navigation.yml` on `dev`. That is its own cleanup, not this branch's.
- **Codex and thermo-nuclear reviews**: no scope points. The thermo-nuclear review kept the one-line helpers as driver vocabulary for the standing branch.

## What was left on `galaxy_ui_driver`

Of its 35 commits, the dataset ones are the seven here plus `edit_dataset_auto_detect_datatype` (scope 4). The upload tests (Spaces→Tabs paste, several local files, inactive user's upload) create datasets but belong to the proposed upload and history group. The tip commit's dataset docstrings are gxui's. Nothing else belongs here.
