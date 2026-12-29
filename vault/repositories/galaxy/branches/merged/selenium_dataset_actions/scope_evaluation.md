Run via Claude Fable 5.2 at default effort.

**Recommendation: the scope as implemented.** The ten tests cover the seven extracted dataset flows plus the Datasets list's three data-changing or navigating actions, which was the gap the first evaluation found. What remains untested on that page (the per-row action menu, select-all, sorting, column toggles) either repeats API calls the branch already exercises or is low value, and none of it is worth parking the branch for. A Purge test for the row menu and a fix for the "delete 1 datasets" wording are the two follow-ups worth keeping; both are small and independent of this branch.

# Scope evaluation: selenium_dataset_actions (second round)

## Possible Decompositions

The branch is 409 added and 19 removed lines over 13 files, one test per commit. Most commits touch `navigation.yml` and `navigates_galaxy.py`, in separate hunks.

**Option A: one PR.** All ten commits in the current order.

**Option B: by page, three PRs.** No ordering constraint between the three.

| PR | Commits | Contents |
|---|---|---|
| History item and Dataset Details | change datatype, convert datatype, Copy Link, Show Related Items, tool stdout/stderr | `DatasetActions.vue` class, `DatasetAttributes.vue` ids, `test_dataset.py`, `test_history_related_filter.py`, `test_history_dataset_state.py` |
| Datasets list | Datasets list, Delete Selected, Copy Selected, history link | `SwitchToHistoryLink.vue` span, `datasets` selectors, the `datasets_list_*` helpers, `history_selector_modal_select` and its use in `history_panel_switch_to` and `upload_activity_helpers.py`, `test_datasets_list.py` |
| Error report | error report | `EmailReportForm.vue`, the `DatasetActions.vue` and `DatasetView.vue` classes, `dataset_error` and `email_report` selectors, the integration test |

**Option C: extraction and expansion, two PRs.** The seven extracted commits first (the alt branch `selenium_dataset_actions_alt_original_scope`), then the three new Datasets list commits on top. The second depends on the first, because the three build on the Datasets list commit's selectors, helpers and test class.

**Option D: by test suite, two PRs.** The error report commit alone, as the only one under `test/integration_selenium` and the only one needing server config; the other nine together. Either can land first.

Ordering inside any PR:
- Change datatype stays ahead of convert datatype: it adds `_assert_success_alert`, which the convert test calls.
- The four Datasets list commits stay in their current order. The first adds `setup_with_driver` and `_assert_rows`, Delete Selected adds `_assert_row_names` and the overlay selector, and the later two use them.
- The Datasets list commits don't depend on the Show Related Items commit. The polish step removed the one shared helper so they could.

## Scopes considered

### 1. As implemented (recommended)

Ten E2E tests of existing dataset UI on `dev`: error report from the bug icon, change and convert datatype, Copy Link, Show Related Items toggling off, tool stdout/stderr on Dataset Details, and four on the Datasets list (order and search, Delete Selected, Copy Selected, the row's history link). Client changes are ids, classes and one span, with no behavior change.

| Pros | Cons |
|---|---|
| <ul><li>Covers every action on the Datasets list that changes data or navigates, through one path each.</li><li>Still a test-only PR: no client behavior changes for a reviewer to weigh.</li><li>Hardened twice; all ten pass under Playwright.</li><li>The seven extracted commits are unchanged in content, so dropping them from `galaxy_ui_driver` stays mechanical.</li></ul> | <ul><li>The per-row action menu is untested, and Purge has no equivalent on the branch.</li><li>Bulk actions are tested with one selected row only.</li><li>Leaves a known wording bug in the dialog the delete test clicks through.</li></ul> |

### 2. Add the per-row action menu

One to four more tests in `test_datasets_list.py` for the menu each row offers (`useDatasetTableActions.ts`): Copy to current history, Show in history, Delete, Purge.

| Pros | Cons |
|---|---|
| <ul><li>Purge is the only destructive action on the page with no test here.</li><li>The invocations list already has `row_actions_toggle` and `row_action` selectors for GTable's menu, so the pattern exists.</li><li>The fixture, row reader and retried assertions are already in the class.</li></ul> | <ul><li>Three of the four repeat what the branch tests: Copy calls the same `copyDataset`, Delete the same `deleteDataset`, and Show in history applies the same hid filter as the history link.</li><li>A second expansion of a branch that began as an extraction; a third hardening round on a memory-tight host.</li><li>Nothing here blocks or changes the ten tests; it adds cleanly later.</li></ul> |

<details>
<summary>Details</summary>

The row menu and the bulk buttons differ in the client code between the click and the API call: the menu has its own confirm dialog (naming the dataset), its own toasts, and copies into the current history without the picker. So a row-menu test is not redundant, but what it would catch beyond the existing tests is wiring in one 120-line composable.

Purge is the exception. `deleteDataset(id, true)` is reached from nowhere else on this page, and the list filters out purged datasets, so a test would assert the row goes and the API shows `purged`. If only one row-menu test is ever written, it should be this one.

I would not park the branch for it. It fits as a follow-up commit or a small PR after this one, and the "Datasets list" decomposition above is the natural place for it to join.

</details>

### 3. Select-all and multi-row bulk actions

Extend the delete and copy tests, or add one, to select several rows or use the header's select-all before a bulk action.

| Pros | Cons |
|---|---|
| <ul><li>Bulk actions exist for several rows; the tests select one.</li><li>`copyHistoryItems` batches in fives, which a one-row test never reaches.</li></ul> | <ul><li>Both tests already hold an unselected row and assert it is untouched, which guards the selection logic.</li><li>Select-all is GTable behavior, shared with other lists.</li><li>`client/src/api/datasets.test.ts` already tests the batching and result order.</li></ul> |

Not recommended. The first evaluation and the test-challenge step both ranked it low, and I agree.

### 4. Fix the "delete 1 datasets" wording

`DatasetList.vue`'s `onBulkDelete` asks "Are you sure you want to delete 1 datasets?" for a single row. The success toast right below it already pluralizes.

| Pros | Cons |
|---|---|
| <ul><li>A one-line fix in the dialog the delete test confirms.</li><li>Related bugs in touched code are usually wanted alongside.</li></ul> | <ul><li>The branch doesn't touch `DatasetList.vue`; its client edits are selectors only.</li><li>It would be the PR's only behavior change, in a PR otherwise reviewable as tests.</li><li>The test doesn't read the dialog text, so nothing on the branch depends on it.</li></ul> |

<details>
<summary>Details</summary>

This is the closest call. Under the usual lean toward fixing adjacent bugs I would fold it in if the branch were still open to changes. It is cosmetic, though, and not a reason to park a hardened branch. It is small enough for John to add at PR time in a minute, or to queue as its own issue; the title and button text ("Delete datasets") have the same slip for a single row.

</details>

### 5. Contract: move the three new commits to their own branch

Return this branch to the seven extracted commits and carry Delete Selected, Copy Selected and the history link on a child branch.

| Pros | Cons |
|---|---|
| <ul><li>Keeps this branch a pure extraction from `galaxy_ui_driver`.</li><li>The alt branch already holds exactly that state.</li></ul> | <ul><li>The child would depend on this branch's Datasets list commit, so it is two stacked PRs for one small page.</li><li>The Datasets list would land again as a read-only table test, the gap the first evaluation found.</li><li>The three commits add no client changes and no risk to the other seven.</li></ul> |

Not recommended. It is a decomposition (Option C above), not a scope problem, and John can choose it at PR time without any rework.

### 6. Sorting, pagination, column toggles and tag edits on the Datasets list

| Pros | Cons |
|---|---|
| <ul><li>Would complete the page.</li></ul> | <ul><li>`DatasetList.test.ts` covers tags, paging and the deleted filter.</li><li>Sorting is server-side and column toggles are local state; neither changes data.</li></ul> |

Not recommended, as in the first evaluation.

### 7. Scopes carried over from the first evaluation

Still declined, for the same reasons: bringing `edit_dataset_auto_detect_datatype` over (gxui's, and it undoes a merged helper), the other history-item buttons and the Permissions tab (unbounded, mostly covered elsewhere), error report variants (covered at cheaper layers), and moving the error report test out (a decomposition, Option D).

The first evaluation also asked whether `test_history_dataset_display_text` and `test_history_dataset_auto_detect_datatype`, which the branch doesn't touch, fail on `dev` CI as they did locally. This round's debriefs don't record an answer. It is a check against the fork CI run, not a scope change, and worth one line in the final debrief.

## Where this round's reviews touched scope

- **Test challenges**: raised the per-row menu (scope 2) and left it for John; declined select-all, sorting and the rest (scopes 3 and 6); noted the wording (scope 4).
- **E2E polish**: made the Datasets list commits independent of the Show Related Items commit, which is what keeps Option B available. Noted the wording again.
- **Codex review**: its two coverage findings (copy and search could pass on over-broad behavior) were fixed inside the existing tests. The unnormalized URL in the Copy Link test is a test robustness point, not scope.
- **Thermo-nuclear review**: extended `history_selector_modal_select` to `upload_activity_helpers.py`, a file outside the original extraction. That is a one-line reuse edit that belongs with the helper, and it stays inside the Datasets list group.
- **Rescope review**: no scope points.

## Follow-ups worth recording

1. A Purge test from the Datasets list's row menu, with `datasets.row_actions_toggle` and `row_action` selectors modeled on the invocations list.
2. The singular wording in the bulk delete confirmation in `DatasetList.vue`.
