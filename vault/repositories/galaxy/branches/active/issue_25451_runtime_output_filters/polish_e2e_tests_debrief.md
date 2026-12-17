Run via Opus 5.5 at default effort.

I moved the "undo the latest editor change" step into a shared helper, and made the output filter E2E test check that each connection is really made and removed. I ran it with Playwright only. Selenium wasn't run.

## Changes

Commit `08cfac88dcf` ("Share the editor's undo-latest-change step, and check connections in the output filter E2E test"):

- **New helper `workflow_editor_undo_latest_change()`** in `lib/galaxy/selenium/navigates_galaxy.py`. It clicks `tool_bar.changes` and then `latest_change`. Two tests used those two clicks: the new test and the existing `test_undo_subworkflow_upgrade`. Both now call the helper.
- **`test_output_filtered_on_optional_input_follows_its_connection`:**
  - After connecting, it asserts the connection with `workflow_editor_assert_connected`. After disconnecting, it asserts the connection is gone with `workflow_editor_assert_not_connected`. Then, if the test fails, the failure shows whether the drag or the output refresh went wrong. Before, both failures looked like "`out_2` didn't change".
  - A comment now says why `latest_change` undoes the disconnection: the output refresh isn't an undoable action. Because the test clicks `latest_change` and not a selector for the disconnect action, it also fails if a refresh ever becomes undoable.
  - I dropped the `editor` local, which nothing used any more.

## Checklist

- **CSS/DOM selectors:** none in the test. It already used `navigation.yml` components and editor helpers.
- **Shared abstractions:** I added the undo helper above. The other steps already use existing helpers.
- **Sleeps:** the test has none. The `open_in_workflow_editor` helper it calls has an uncommented `sleep_for(UX_RENDER)` after auto-layout. That helper was already there and many tests share it. Auto-layout animates node positions and nothing in the DOM marks when it finishes, so I left it alone.
- **Screenshots:** the test already captures `workflow_editor_output_shown_by_connection`. Many other tests cover the editor, so this isn't the only test of the component, and I added no screenshots.
- **DOM decoration:** not needed. Output terminals already carry `output-name`, which `node.output_terminal(name=...)` reads. Connect and disconnect actions in the Changes panel have no `data-type` attributes. I didn't add any, because `latest_change` is the selector that also catches an undoable refresh.
- **Client refactor:** not needed. The branch targets `dev`, but nothing in the client gets in the test's way.

## Tests run

All runs used Playwright, against this worktree's own Galaxy and Vite on ports 8090 and 5180, started with the bash port of `galaxy_e2e.sh`. I stopped both servers by PID afterwards.

- `test_output_filtered_on_optional_input_follows_its_connection` and `test_undo_subworkflow_upgrade`: 2 passed.
- `test_output_filtered_on_optional_input_follows_its_connection`, run twice more to check it's stable: passed both times.
- ruff, black and isort: clean on both changed files.

## Not acted on

- **Selenium wasn't run.** The skill's script needs zsh, which this host doesn't have, and the bash port only supports Playwright.
- **The uncommented sleep in `open_in_workflow_editor`.** It was already there, and replacing it needs a signal that auto-layout has finished, which the editor doesn't give.
