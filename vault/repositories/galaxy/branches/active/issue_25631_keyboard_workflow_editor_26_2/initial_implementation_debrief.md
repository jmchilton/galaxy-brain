# Initial implementation debrief

Keyboard users can now open a step in the workflow editor, and Enter on Connect output no longer changes the connection.

## What changed

- `ConnectionMenu.vue`: entries act on keydown instead of keyup, and ignore the repeats of a held key. Before, releasing the Enter that opened the menu triggered its first entry. Entries accept Space too.
- `Node.vue`: each step has a button, first in its Tab order, named like "Open step 2: first_cat". It covers the step, but the mouse passes through it, so clicking, double-clicking and dragging work as before.
- The Enter handlers on the step's header and body are gone. The header and body couldn't take focus, so the handlers only ran for Enter on a control inside the step, and opened the step on top of what that control did.
- `tab_to` moved from the workflow editor tests to the shared Selenium mixin. The two sibling branches make the same move, so whichever merges later has a trivial conflict.

## Behavior to know about

- #25498 (open, `dev`) rewrites `ConnectionMenu.vue`, keeps acting on keyup, and edits `Node.vue`. Whichever merges second will conflict and must keep the keydown handling.
- In `Node.test.ts`, "keeps Enter on the tool recommendations button from activating the node" pressed Enter on the header to show that activating works. It now clicks the new button for that part.

## Tests

- Six unit tests were red first; all 408 in `Workflow/Editor` pass. `vue-tsc` is clean.
- New browser test `test_open_step_and_connection_menu_with_enter`: red before the change (the connection was removed by the Enter that opened the menu), and passes on Playwright and Selenium after it, as does `test_aria_connections_menu`.

## Snapshot

```
created …/issue_25631_keyboard_workflow_editor_26_2/differential-review/snapshots/20261230T230111Z-implementation-e4222b7e902e.json
  implementation @ e4222b7e902e vs origin/release_26.2 (merge-base 30c72493f837)
  first snapshot: 2 commits, 6 files, 15 hunks
```
