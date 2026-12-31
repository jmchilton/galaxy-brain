Run via Claude Fable 5.2 at default effort.

I recommend the branch as implemented, with no expansion and no contraction. Both earlier expansions are in, every helper and selector on the branch has a caller, and none of the remaining ideas is small, safe and clearly inside the rule of selectors and inert attributes at the same time. The ideas worth keeping are listed as follow-ups at the end; the two with the most value are the `data-step-rebuilding` marker (a child branch, once John decides on new client state) and the exact-title search when opening a workflow by name.

# Scope evaluation (third round)

Evaluated at `66577393524`: seventeen commits on `bdcf3575aba`, 280 lines added and 73 removed in eleven files. Two lines are client code, both inert attributes (`data-loading` on the editor's Save button and `data-description` on the invocation report). The branch still merges cleanly with `jmchilton/selenium_upload_history_tests` (`git merge-tree` exits 0).

I read the code and the debriefs only. Nothing was run.

The process asks me to lean toward a modest expansion when torn. I am not torn here. The two expansions that fit that description have been applied, and what remains falls into three groups: changes that need new client state or new framework features, changes to how about fifty existing call sites behave with no test on the branch needing them, and extra tests that repeat coverage that already exists. A third expansion would also cost a round trip to a human, and none of these is worth one.

## Possible Decompositions

The branch is over 100 lines, so here is how it could split. This is for John to decide later; I am not recommending a split. Commit numbers are positions in `git log --reverse bdcf3575aba..HEAD`.

**Infrastructure, then tests (two PRs).**

1. Commits 1 to 9: the exact-title card pick, `workflow_search_term` with its unit test, `_with_workflow_card`, Delete inside the card retry, the Published tab wait, the dropped publish helper, the report marker with the `invocations.report` selectors and the two run tests moved onto them, the save wait, and `_saved_steps_by_label`. The baseline refactor debrief confirms these stand alone in this order, and each has existing callers.
2. Commits 10 to 17: the eight tests, each with the helper or selector only it uses. This PR depends on the first.

The first PR would show no new test for its hooks, only the existing tests they harden.

**By area (three PRs that can land in any order).**

1. Workflow list: commits 1 to 6, then 10, 11, 12 and 15 (open by name, card lookup, delete, publish, download). It touches `navigates_galaxy.py`, three `navigation.yml` lines, the unit test and the management and sharing test files.
2. Workflow editor: commits 8, 9, 16 and 17 (save wait, saved steps helper, hide output, runtime parameter). It is the only one that touches `Index.vue`, and the rebuild marker would follow it.
3. Invocation report: commits 7, 13 and 14 (report marker and selectors, the two Report tab tests). It is the only one that touches `InvocationReport.vue`.

Each PR pairs its hooks with the tests that use them, and the three touch different regions of `navigates_galaxy.py` and `navigation.yml`.

**The save wait alone, then the rest.** Commit 8 as its own PR, because it is the one commit that changes how about eighty existing save call sites wait. Commits 16 and 17 depend on it; nothing else does.

## As implemented (recommended)

Nine helper, refactor and test-hook commits, then eight tests: open by a name with a colon, open by a name of short words, publish from the sharing page, the invocation Report tab with datasets and with collections, the card's Download link, hide an output, and set a parameter at runtime.

| Pros | Cons |
|---|---|
| <ul><li>It meets the request and both conditions the coordinator set: mostly new tests and test infrastructure, and two inert attributes in the client.</li><li>Every helper, selector and marker has a caller, and the three review rounds left no structural finding open.</li><li>It needs no further decision, so it can go to review now.</li></ul> | <ul><li>Ten existing editor tests still sleep before saving after a form change; the commit message says so.</li><li>Opening a workflow by name still reads one page of 24 cards.</li><li>`test_change_datatype` still passes by timing, as it does on `dev`.</li></ul> |

## A `data-step-rebuilding` marker (follow-up child branch, pending a decision)

A counter in the editor's `Index.vue` would mark the Save button while a step rebuild is queued or running, so `save_after_node_form_changes` and the rebuild sleeps could wait on it. The recipe is in `earlier_drafts/1/scope_evaluation.md`.

| Pros of adding it here | Cons of adding it here |
|---|---|
| <ul><li>It is the only sound fix for the ten call sites that sleep before saving.</li></ul> | <ul><li>It is new client state, which the branch's rule excludes, and it is already waiting on a human decision.</li><li>No test on the branch needs it: the runtime parameter test waits on real state.</li><li>It carries the only medium risk among these ideas, and checking it means several runs of the half-hour editor file.</li></ul> |

I agree with both earlier evaluations. If John approves it, build it as a child branch on top of commit 8, so a review of editor state does not hold up the tests.

## Search an exact title with a quoted `name:` filter (follow-up)

Opening by name would first search `name:'<title>'`, which the server matches by equality, so a title of short words behind 24 newer workflows is found.

| Pros | Cons |
|---|---|
| <ul><li>It closes a real limit that Codex found, and the server support exists (`text_column_filter` compares a quoted term by equality).</li></ul> | <ul><li>The helper also accepts part of a name, and about fifty call sites use it, some with partial names (`TestWorkflow1` for a workflow titled `TestWorkflow1 (imported from URL)`). An exact search would have to fall back to the present search, which means two searches and two debounces on every partial lookup.</li><li>Titles holding a quote or a colon need their own handling inside the quoted filter, which I have not verified.</li><li>A test of it needs 25 workflows, and no test on the branch or on `dev` is failing for lack of it.</li><li>The limit is the same on `dev`, and the helper's docstring states it.</li></ul> |

<details>
<summary>Why not now</summary>

This is the idea closest to the line. It is test infrastructure and it changes no product code. It stays a follow-up because it changes the search every open, run, preview and delete by name performs, and the branch has just finished three rounds of making that lookup stable. Changing it again for a case nothing exercises would need the management, sharing and editor files rerun for a benefit no current test would show.

</details>

## Fix `test_change_datatype`'s dependence on timing (follow-up)

After the test confirms a save with errors, its next click on the output's configure toggle lands before the saved workflow reloads; with a save-finished wait in between, the click closes the section it means to open and the test fails.

| Pros | Cons |
|---|---|
| <ul><li>It is an existing test that would break under a slower reload, in a file the branch touches.</li></ul> | <ul><li>The test passes on `dev` and on this branch, and the branch does not change the lines involved; it saves through the button directly, not through `workflow_editor_click_save`.</li><li>The fix needs a look at what the editor shows after the reload (whether the configure section stays open), which means browser time, and one attempt has already been backed out.</li><li>It belongs with the rebuild marker, which is where the editor's save and reload waits would be reworked.</li></ul> |

## More report coverage (not recommended)

Four ideas: a parameter input row in the report, a Report tab test for a workflow with a custom report, a step marker in the report's workflow section, and clicking the invocation's own card when opening the report.

| Pros | Cons |
|---|---|
| <ul><li>Each is small, and the report selectors now have the shape to take them.</li></ul> | <ul><li>The report has had two expansions already; the tab is now tested for datasets and for collections, and custom reports are tested on the standalone route by the two run tests the branch moved onto the new selectors.</li><li>A step marker is a new attribute on a Markdown element shared with pages, for one text check that is already scoped to the workflow section.</li><li>Opening the latest invocation is followed by an assertion that the page is for this run's invocation, so a wrong card fails loudly; a selector by card id would change a shared helper for no test that needs it.</li><li>A parameter row is one more workflow run for a third variant of the same table.</li></ul> |

## Runs proving a hidden output is hidden and a runtime parameter is prompted for (not recommended)

The two editor tests stop at the saved step. The idea is to run the saved workflow as well.

| Pros | Cons |
|---|---|
| <ul><li>It would show the editor's change taking effect in a run.</li></ul> | <ul><li>Both effects are covered from the saved format already: `test_runtime_parameters_simple` drives a runtime value through the run form, and the API tests run workflows that hide outputs.</li><li>The saved step is the direct evidence of what the editor control did.</li><li>Each adds a job run to a file that already takes over half an hour.</li></ul> |

## A real browser download in `test_download` (not recommended)

The test checks where the Download button points and that the route answers as an attachment with the workflow's file name.

| Pros | Cons |
|---|---|
| <ul><li>It would catch a click handler that swallows the click.</li></ul> | <ul><li>The framework has no download handling on either backend, so this is a new framework feature with two implementations, one of which cannot be run on this host.</li><li>It deserves its own branch with several tests to use it.</li></ul> |

## Replace the sleeps in `open_in_workflow_editor` and `workflow_editor_dismiss_state_upgrade_modal` (not recommended)

Each sleeps one second in every editor test.

| Pros | Cons |
|---|---|
| <ul><li>About two seconds saved per editor test.</li></ul> | <ul><li>Auto layout has no completion signal in the page, and the modal sleep waits for something that usually never appears, so each needs a new client hook.</li><li>Every editor test passes through both; a wrong signal would make the whole file flaky.</li><li>Neither sleep hides a lost edit.</li></ul> |

These belong with the rebuild marker's child branch.

## Contraction: split the save wait out (not recommended)

Commit 8 changes the shared save helpers and so how about eighty existing call sites wait.

| Pros | Cons |
|---|---|
| <ul><li>The widest-reaching change would be reviewed and reverted on its own.</li></ul> | <ul><li>The two new editor tests read the workflow back right after saving and depend on it.</li><li>It is test infrastructure of the kind the coordinator approved, and the whole editor file has passed with it.</li><li>It is already one commit ahead of the tests, so it can be split when the PR is opened with no rework (see the decompositions above).</li></ul> |

## Smaller points from the debriefs (leave as they are)

- **`client/src/utils/navigation/schema.ts` is not regenerated.** It is already behind on `dev`, so regenerating would pull unrelated drift into the branch.
- **"Loading dataset" shown while a collection loads in the report.** It is cosmetic product text; listed below as a product note, not fixed.
- **Expanding a collection inside the report.** The steps tab test already expands a collection through the same component.
- **Renaming `assert_workflow_has_changes_and_save`, and passing a wait type through it.** Both are churn across more than forty callers.
- **Splitting `navigates_galaxy.py` or `test_workflow_editor.py`.** Each is a project of its own and would collide with the sibling branch.

## Follow-ups to list in the final debrief

1. The `data-step-rebuilding` marker, as a child branch once John decides on new client state. It would also be the place to fix `test_change_datatype`'s dependence on timing and to weigh markers for the two editor-opening sleeps.
2. An exact-title search with a quoted `name:` filter when opening a workflow by name, with a fallback to the present search for partial names and a test with more than 24 workflows.
3. Download handling in the test framework for both backends, with `test_download` as its first user.
4. Product notes, not fixed: the report shows "Loading dataset" for a collection that is loading, and `schema.ts` is behind `navigation.yml` on `dev`.

## Summary of what to implement

Nothing. The branch is recommended as it stands at `66577393524`.
