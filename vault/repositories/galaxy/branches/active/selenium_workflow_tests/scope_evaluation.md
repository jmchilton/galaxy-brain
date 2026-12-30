Run via Claude Fable 5.2 at default effort.

I recommend a modest expansion: keep everything on the branch, and add three small pieces of test infrastructure before the test commits. They are (1) the two `test_workflow_run.py` report tests moved onto `invocations.report_component`, (2) `workflow_delete_by_name` moved inside the card retry through `_with_workflow_card`, and (3) a `data-step-rebuilding` marker on the editor's Save button, limited to replacing the sleep in `save_after_node_form_changes` and the four sleeps whose comments name the step rebuild. I do not recommend the browser download, the two sleeps on opening the editor, dropping the unit test, or splitting the save wait out of the branch.

# Scope evaluation

Evaluated at `b198d821172` (fifteen commits on `bdcf3575aba`): 196 lines added and 53 removed in ten files. The branch merges cleanly with `jmchilton/selenium_upload_history_tests` (`git merge-tree` exits 0), and none of the recommended changes falls in a region that branch edits.

## Possible Decompositions

The branch is over 100 lines, so here is how it could split. This is for John to decide later; I am not recommending a split.

**Option A: infrastructure, then tests (two PRs).**

1. Commits 1 to 8: the card lookup changes, `workflow_search_term` and its unit test, `_with_workflow_card`, the Published tab wait, the dropped publish helper, the report `data-description`, the save wait and `_saved_steps_by_label`. About 75 lines in `navigates_galaxy.py`, `navigation.yml`, `framework.py`, two `.vue` files and the editor test file. The recommended expansions would all land here.
2. Commits 9 to 15: the seven tests, each with the helper only it uses. This PR depends on the first.

The baseline refactor debrief already confirms the first eight commits stand alone in this order. The cost is that the first PR has no new test showing what its hooks are for, apart from the existing tests it speeds up.

**Option B: by area (three PRs, the last two independent of each other).**

1. Workflow list: commits 1, 2, 3, 4, 5, 9, 10, 11 and 13 (open by name, card lookup, publish, download). Touches `navigates_galaxy.py`, two `navigation.yml` lines and the management and sharing test files.
2. Workflow editor: commits 7, 8, 14 and 15 (save wait, saved steps helper, hide output, runtime parameter), plus the rebuild marker if it is added. Touches `Index.vue`.
3. Invocation report: commits 6 and 12, plus the report test move if it is added. Touches `InvocationReport.vue`.

Each PR here pairs its hooks with the tests that use them. The three touch different regions of `navigates_galaxy.py` and `navigation.yml`, so they could land in any order.

**Option C: the save wait alone, then the rest.** Commit 7 (with the rebuild marker, if added) as one PR, because it is the only change that alters how about eighty existing call sites behave. Everything else follows; commits 14 and 15 depend on it. This is the contraction discussed below, expressed as an ordering instead of a removal.

## As implemented

Eight helper, refactor and test-hook commits, then seven tests: open by a name with a colon, open by a name of short words, publish from the sharing page, the invocation Report tab, the card's Download link, hide an output, and set a parameter at runtime.

| Pros | Cons |
|---|---|
| <ul><li>Meets the request and the coordinator's rule: only two inert attributes in the client.</li><li>Every helper has a test that needs it.</li><li>The whole editor file has been run green with the save wait.</li></ul> | <ul><li>Commit 7's message admits a known gap: saves after a node form change still rely on a sleep.</li><li>`invocations.report_component` has one caller while two existing tests use the raw selector it replaces.</li><li>`_with_workflow_card` was built for helpers that do more than click, and the one existing helper that does more than click does not use it.</li></ul> |

## Move the two `test_workflow_run.py` report tests onto `invocations.report_component` (recommended)

`test_execution_with_custom_invocation_report` and `test_execution_with_images_in_report` each wait on a raw `.markdown-component`. The route they open (`workflows/invocations/report`) renders the same `InvocationReport.vue` that now carries the `data-description`, so the new target applies.

| Pros | Cons |
|---|---|
| <ul><li>Two lines. Removes the only raw `.markdown-component` selectors in the Python tests.</li><li>Gives the new target three callers and checks the attribute on the standalone report route as well as the tab.</li></ul> | <ul><li>Touches a test file the branch does not otherwise touch.</li><li>Both tests run a workflow, so each check takes a minute or two.</li></ul> |

<details>
<summary>What to do</summary>

- In `lib/galaxy_test/selenium/test_workflow_run.py`, replace both `self.wait_for_selector_visible(".markdown-component")` lines (1119 and 1134) with `self.components.invocations.report_component.wait_for_visible()`.
- Fold into commit 6 (`440143bdca2`, "Mark the invocation report with a data-description for tests") so the targets have a caller at that commit; add a sentence to its message.
- Run the two tests under Playwright.
- Size: two lines. Risk: low. The only way it fails is if the standalone route did not render the attribute, which the router import says it does.

</details>

## Move `workflow_delete_by_name` inside the card retry (recommended)

`workflow_delete_by_name` gets its card back from `_workflow_card_action` and then looks up and clicks the Delete item on that card outside the retry. If the list reloads between the two, the card is stale and nothing retries. `_with_workflow_card` exists on this branch for exactly this shape.

| Pros | Cons |
|---|---|
| <ul><li>Fixes a latent race in code the branch already reworked, and gives `_with_workflow_card` a second real consumer.</li><li>About ten lines, with two existing tests covering it.</li></ul> | <ul><li>No flake has been observed, so the gain is preventive.</li><li>A retry must not click the drop-down a second time, which would close the menu; the helper needs one guard for that.</li></ul> |

<details>
<summary>What to do</summary>

- Rewrite `workflow_delete_by_name` in `lib/galaxy/selenium/navigates_galaxy.py` to pass a function to `_with_workflow_card(name, ...)`. The function finds the Delete item on the card, clicks the card's drop-down only if the item is not displayed, waits for the item to be displayed (the existing `_wait_on` with `UX_RENDER`), and clicks it. The confirm dialog click stays outside, after the call.
- Keep `_workflow_card_action` as it is for `workflow_bookmark_by_name` and the other click-only callers.
- New refactor commit directly after commit 3 (`ce4083ae697`).
- Run `test_workflow_management.py::test_workflow_delete` and `::test_workflow_bookmark_and_delete_by_exact_title`, which between them cover its two call sites.
- Size: about ten lines changed in one method. Risk: low.

</details>

## A marker while a step rebuild is pending (recommended, in a bounded form)

A node form change posts to `build_module` and applies the reply to the step; a save that goes out first loses the change. Tests cover this with a one second sleep in `save_after_node_form_changes` (twelve callers, counting the new runtime test) and in about fifteen sleeps placed before a save. The bounded form adds the marker, makes every save wait for it, and removes only the sleeps that are known to wait for a rebuild.

| Pros | Cons |
|---|---|
| <ul><li>Closes the gap commit 7's message admits, and replaces a race with a wait. The Codex review found exactly this race in a new test on this branch.</li><li>The client change is about six lines and inert: a counter and one attribute.</li><li>Every save helper gains the wait, so future tests need no special save call.</li></ul> | <ul><li>It is a little more than a selector: a counter in `Index.vue`, so the coordinator should confirm it counts as an inert hook.</li><li>The editor file takes over half an hour to run and cannot be run under Selenium on this host.</li><li>Only five of the roughly sixteen sleeps go. The rest follow label, annotation, post job action, connection or debounced edits that do not pass through `build_module`.</li></ul> |

<details>
<summary>What to do, and why it is bounded</summary>

Why a selector alone is not enough. A node already shows a spinner while its `build_module` request runs (`Node.vue`, `isLoading`). But `onSetData` sends rebuilds through a `LastQueue` with a one second throttle, so a second change to the same step can sit queued, with no spinner, for up to a second. Only the promise `onSetData` returns covers both the queued and the running time.

Steps:

- `client/src/components/Workflow/Editor/Index.vue`: add `const pendingStepRebuilds = ref(0);`. In `onSetData`, increment it before `lastQueue.enqueue(...)` and decrement it in a `.finally(...)` on the returned chain (superseded edits resolve with `undefined`, so they decrement too). On the Save button, beside `data-loading`, add `:data-step-rebuilding="pendingStepRebuilds > 0 || undefined"`.
- `client/src/utils/navigation/navigation.yml`: add `save_button_rebuilding: '#workflow-save-button[data-step-rebuilding]'` under `workflow_editor`, next to `save_button_idle`.
- `lib/galaxy/selenium/navigates_galaxy.py`: in `workflow_editor_click_save`, wait for `save_button_rebuilding` to be absent (with the `DATABASE_OPERATION` wait type) before the click. `assert_workflow_has_changes_and_save` and `workflow_create_new` get it through that call.
- `lib/galaxy_test/selenium/test_workflow_editor.py`: delete `save_after_node_form_changes` and call `assert_workflow_has_changes_and_save` at its twelve call sites. Remove the four sleeps, and their comments, that say the step rebuild has no marker (before the saves near lines 277, 289, 312 and 358, in the collection type tests).
- Leave every other sleep before a save. In particular leave the two around the sample sheet column definitions (near line 381): `FormInputCollection.vue` holds those edits behind a 500 millisecond timer before `onSetData` is called, so the marker would not be up yet.
- New commit directly after commit 7 (`47d5be1416d`). Reword the last paragraph of commit 7's message, which says these sleeps stay. Commit 15's test then saves with `assert_workflow_has_changes_and_save`.

Checks: the twelve former `save_after_node_form_changes` tests and the four collection type tests, three times each; then the whole editor file once in chunks; `test_workflow_editor_undo_redo.py`; `prettier` and `eslint` on `Index.vue`.

Risks to check while implementing:

- A rebuild reply updates the step, which can re-render the form. If that re-render emits a second `onSetData`, the marker would come back after the wait passed. The form guards against its initial emit, but I could not rule this out by reading.
- The wait assumes `onSetData` has been called by the time the test's click or keystroke returns. The form's watchers flush synchronously and I found no debounce on text inputs, but selects and the column definitions timer show the pattern exists.

Drop rule: if any of the sixteen tests fails in the three runs and the cause is not a one-line fix, drop this commit and leave the branch as implemented. Nothing else depends on it.

Size: about six client lines, one selector, two lines in the save helper, and about twenty-five lines in the editor tests (mostly one-line call renames). Risk: medium, bounded by the drop rule.

</details>

## Replace the sleeps in `open_in_workflow_editor` and `workflow_editor_dismiss_state_upgrade_modal` (not recommended)

Each sleeps one second per editor test: one after clicking auto layout, one before checking whether the state upgrade modal is shown.

| Pros | Cons |
|---|---|
| <ul><li>Would save about two seconds in each of the 84 editor tests.</li><li>The modal check could wait for the canvas loading overlay to go, using existing markup.</li></ul> | <ul><li>Auto layout has no completion signal in the page; a wait for it needs a new hook in the layout code.</li><li>Every editor test passes through both helpers, so a wrong signal makes the whole file flaky, for a saving of under three minutes in a half-hour file.</li><li>Neither sleep hides a correctness race the way the rebuild sleep does.</li></ul> |

<details>
<summary>Details</summary>

The modal half is feasible without a client change: `stateMessages` is set inside `loadEditorData`, before `loadingWorkflow` and `initialLoading` clear, so "canvas present and `.galaxy-loading-shade` gone" should mean the modal has been raised if it is going to be. I leave it out because doing only that half gives about eighty-four seconds, and because this is the helper the sharing and run tests also reach the editor through. It would suit a later branch that also gives auto layout a marker.

</details>

## Perform a real browser download in `test_download` (not recommended)

The test now checks the Download button's full URL and fetches that route through the API. A real download would click the button and read the saved file.

| Pros | Cons |
|---|---|
| <ul><li>Would cover the browser's handling of the response (content disposition, file name).</li></ul> | <ul><li>Neither backend has download support in the test framework: Selenium only sets a download directory in `driver_factory.py`, and the Playwright backend has nothing. This would be a new cross-backend feature, not a test.</li><li>The Selenium half could not be run on this host.</li><li>`dev` already checks download links by URL elsewhere (`workbook_download_url`), so the current test follows the house pattern.</li></ul> |

## Drop the unit test of `workflow_search_term` (not recommended; keep it)

`test/unit/selenium/test_workflow_index.py` has one test of a five-line pure function. A test challenge said its rules would drop it because the colon E2E test covers the same behaviour.

| Pros of dropping | Cons of dropping |
|---|---|
| <ul><li>One fewer file; the E2E test was shown red on `dev` and green here.</li></ul> | <ul><li>The request named it.</li><li>`test/unit/selenium` on `dev` already holds twelve files of unit tests for this test infrastructure, so it is in keeping.</li><li>It runs in milliseconds and is the only place the "longest part" rule is written down as an expectation.</li></ul> |

<details>
<summary>Optional one-line addition</summary>

The quality review noted that a name with several colons is searched by its longest part only. If the test stays, one more assertion would pin that: `assert workflow_search_term("a: bb: c") == "bb"`. Fold into commit 2 (`77db60debb8`). This is optional and I do not count it among the three recommended changes.

</details>

## Contraction: split the save wait out of this branch (not recommended)

Commit 7 changes three shared save helpers. Its diff is small (22 lines added, 17 removed) but it changes how about eighty existing call sites wait (fifty of `assert_workflow_has_changes_and_save`, seven of `workflow_editor_click_save`, twenty-five of `workflow_create_new`).

| Pros | Cons |
|---|---|
| <ul><li>The riskiest change would be reviewed and reverted on its own.</li><li>The remaining branch would be closer to the six commits asked for.</li></ul> | <ul><li>The two new editor tests read the workflow back right after saving; without the wait they would return to the sleep the Codex review flagged.</li><li>The coordinator approved test infrastructure improvements, and this one cut the editor file from 2653 to 2027 seconds with all 84 tests green.</li><li>It is already its own commit ahead of the tests, so John can still split it at PR time (Option C above) without any rework.</li></ul> |

## Summary of what to implement

1. Fold the two `test_workflow_run.py` selector changes into commit 6.
2. Add a refactor commit after commit 3 that moves `workflow_delete_by_name` onto `_with_workflow_card`.
3. Add a commit after commit 7 with the `data-step-rebuilding` marker, the wait in `workflow_editor_click_save`, the removal of `save_after_node_form_changes` and of the four rebuild sleeps; apply the drop rule if it does not hold up.

Together these add roughly fifty changed lines, all in test infrastructure or existing tests, plus six inert lines in `Index.vue`. The branch stays mostly new tests and test infrastructure, and stays clear of the regions the sibling branch edits.
