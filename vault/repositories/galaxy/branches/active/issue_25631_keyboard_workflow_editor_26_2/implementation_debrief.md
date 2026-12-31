# Implementation debrief

STATUS: BLOCKED on a scope decision. Six commits on `release_26.2`, head `8c9ae6843f1`, pushed. It is complete and can ship as it is.

## Decide

**Also keep the focus when the step's settings are maximized or minimized?** The two buttons replace each other, so using one with the keyboard loses the focus. The second [scope evaluation](scope_evaluation.md) recommends making them one button. The bug is older than this branch and not in the issue.

- **Take it:** a small change to `NodeInspector.vue` and a few lines in the browser test. It then needs a short review and a rerun of `test_open_step_and_connection_menu_with_enter`. All other reviews and tests still apply. It adds a small conflict with #25498, which edits the same buttons.
- **Leave it (suggested):** the branch is READY now, and this can be its own small fix.

## What it does

- **Steps:** each has a button that opens its settings and moves the focus there. Closing the settings returns it to the step.
- **Connection menu:** the Enter that opens it no longer changes the connection. Space works too, and Escape closes it and returns to Connect output.
- **Disconnect:** the button has a name, and the focus goes to the step when it disappears.
- **Read-only graphs:** they no longer offer Connect output, which could change the connections shown.

Re-scoped once, to add moving the focus; the smaller version is kept in [alts/original_scope.md](alts/original_scope.md).

## Worth knowing in review

- Closing the settings or disconnecting with the mouse also moves the focus to the step. No ring shows, but the next Enter or Space opens the step.
- In read-only graphs the step's button is named "Select step", because there are no settings to open.

## Tests

- All 77 tests in `test_workflow_editor.py` pass on Playwright at `8c9ae6843f1`, over two runs. In the first, 65 passed and 12 hit page-load timeouts while the machine was overloaded; those 12 passed on a rerun.
- `test_open_step_and_connection_menu_with_enter` (new) and `test_aria_connections_menu` also pass on Selenium.
- The Workflow and store unit tests pass (1,073), and type checking is clean. mypy reports one error, in `notification.py`, which the base has too.
- No screenshot shows the open connection menu or the focus inside the settings; the tests check both.

## Conflicts

- **#25498** (open, `dev`) conflicts in `ConnectionMenu.vue`, `NodeInput.vue`, `NodeInspector.vue` and two test files. Whichever merges second has to keep the keydown handling and the `leaveMenu` event.
- `NodeOutput.test.ts` conflicts with `dev`.

## Reviews

[Screenshots](screenshot_debrief.md), [normal review](subagents/normal_review.md), [re-scope review](subagents/rescope_review.md), [test challenges](test_challenges_debrief.md), [E2E polish](polish_e2e_tests_debrief.md), [Codex](codex_review.md), [code quality](thermo_nuclear_review.md), [baseline](baseline_refactor.md), [scope](scope_evaluation.md). One subagent ran the last round's test, quality, baseline and scope steps, not one each.

## Snapshot

```
created …/galaxy-brain/vault/repositories/galaxy/branches/active/issue_25631_keyboard_workflow_editor_26_2/differential-review/snapshots/20261231T005450Z-hardening-8c9ae6843f1e.json
  hardening @ 8c9ae6843f1e vs origin/release_26.2 (merge-base 30c72493f837)
  since 20261230T230111Z-implementation-e4222b7e902e:
    commits: 0 same, 0 rebased, 2 changed, 4 new, 0 dropped
    hunks:   7 carried, 6 changed, 18 new, 2 dropped
    new     a0f32e4cfcd9 Move tab_to into the shared Selenium mixin
    new     e3d5333cfd1f Retry reading the focused entry of the connection menu
    changed 06c5fed23965 Stop Enter on Connect output from changing the connection (2 differing hunks)
    changed db0ff9cb76c0 Let keyboard users open a step in the workflow editor (3 differing hunks)
    new     7640381c8643 Don't offer Connect output in read-only workflow graphs
    new     8c9ae6843f1e Keep the keyboard focus near the step being edited
```
