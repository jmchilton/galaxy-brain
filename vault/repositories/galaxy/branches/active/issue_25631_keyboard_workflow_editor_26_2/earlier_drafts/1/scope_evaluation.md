Run via Opus 5.6 at high effort.

# Scope evaluation

**Recommendation: expand modestly. Move the focus into the step's settings when they open and back to the step when they close, and fix three small keyboard problems in the connection controls (scope 2).** Both workflow editor rows of the issue are covered as implemented, so this is about finishing the path they open up.

## Possible Decompositions

The branch adds about 135 lines, about three quarters of them tests. It could split into three PRs, in this order:

1. **Test helpers:** `a0f32e4cfcd` (`tab_to`) and `e3d5333cfd1` (`assert_focused_text_is`). No client changes. The first commit is shared with the notebook branch.
2. **Connection menu:** `06c5fed2396` and `7640381c864`. Enter no longer changes the connection, and read-only graphs don't offer Connect output.
3. **Step button:** `db0ff9cb76c`. The browser test covers the menu and the button, so it would come here or be split in two.

2 and 3 don't depend on each other apart from that test. The connection controls in scope 2 below would go with 2, and the focus change with 3.

## 1. As implemented

Each step has a button that opens it, the connection menu ignores the key press that opened it and accepts Space, and read-only graphs don't offer Connect output.

| Pros | Cons |
|---|---|
| <ul><li>Covers both workflow editor rows of the issue</li><li>Small, reviewed and tested</li></ul> | <ul><li>After opening a step, a keyboard user has to Tab past every later step and comment to reach its settings</li><li>Closing the settings loses the focus</li><li>Leaves nearby keyboard problems in files it already edits</li></ul> |

## 2. Focus on open and close, plus the connection controls (recommended)

Opening a step with its button moves the focus to the settings, and closing them returns it to that step's button. The other three fixes are listed in the details.

| Pros | Cons |
|---|---|
| <ul><li>Makes the new button useful in a workflow with many steps</li><li>Closes the follow-up the review named</li><li>The mouse is unaffected: it never reaches the button, so the button's click only comes from a keyboard or a screen reader</li><li>All in the components this branch edits, plus the inspector that they open</li></ul> | <ul><li>Adds an estimated 40 to 60 lines of client code, plus tests</li><li>Touches `NodeInspector.vue`, `NodeInput.vue` and possibly `Index.vue`, which #25498 also edits</li><li>Needs another review and browser run</li></ul> |

<details>
<summary>What was found in the code</summary>

- **Focus on open:** `NodeInspector` is rendered in `WorkflowGraph.vue`'s slot, after all steps, comments and the minimap, and nothing focuses it. Its form loads late (`IdleLoad`), so the focus should go to the heading or the panel itself, which are there at once.
- **Focus on close:** the close button only sets `activeNodeId` to null. The inspector is removed along with the focused button.
- **Disconnect control in `NodeInput.vue`:** it can be reached with Tab and works, but has no accessible name. Its `title` is the reason a connection is invalid, which is normally empty. It needs a label such as "Disconnect input1". It also disappears when used, so the focus is lost.
- **Leaving the connection menu:** Escape does nothing; the menu only closes when the focus leaves it. `NodeOutput.vue` tries to return the focus on closing, but to an element that can't take it. Escape should close the menu and focus Connect output again.
- **Unlabelled steps in the connection menu:** they are listed as "step 2: null" (or "undefined" just after adding one). #25498 fixes this on `dev` with `step.label || step.name`; the same one-line change works here.

These come from reading the code, not from trying them in a browser.

</details>

## 3. Scope 2 plus selecting several steps with the keyboard

Shift+click adds a step to the selection, and the only other way is dragging a box. Shift+Enter on the step's button could do the same.

| Pros | Cons |
|---|---|
| <ul><li>The other mouse-only action on a step's header and body</li><li>Probably a one-line handler, since `toggleSelected` exists</li><li>Makes duplicating and deleting several steps possible by keyboard</li></ul> | <ul><li>Nobody has asked for it, and the issue doesn't list it</li><li>Needs a way to find the shortcut and to announce that a step is selected</li></ul> |

## 4. All mouse-only actions on the canvas

Also move steps with the arrow keys, and add and edit comments without a mouse.

| Pros | Cons |
|---|---|
| <ul><li>Would make the whole canvas usable by keyboard</li></ul> | <ul><li>New features with their own design questions, not fixes for a release branch</li><li>Auto Layout already gives keyboard users a way to arrange steps</li><li>Overlaps #25498's changes to dragging</li></ul> |

## 5. Names of the output buttons in `NodeOutput.vue`

The checkbox and eye buttons beside each output work with a keyboard. Their names are long hints that don't say which output they belong to, and the checkbox doesn't say whether it is checked.

| Pros | Cons |
|---|---|
| <ul><li>Same component, small change</li></ul> | <ul><li>A screen reader problem, while the issue is about keyboard access</li><li>Best done for all of a step's buttons together ("clone node" and "destroy node" don't name the step either)</li></ul> |

## 6. Narrower: only the two rows of the issue

Drop hiding Connect output in read-only graphs, and keep the button to the editor.

| Pros | Cons |
|---|---|
| <ul><li>Slightly smaller diff</li></ul> | <ul><li>A keyboard could still change the connections shown in a read-only graph</li><li>Steps in invocation graphs open details too, and would stay mouse-only</li></ul> |

## Coordination with #25498

It targets `dev`, still acts on keyup in `ConnectionMenu.vue`, and opens the same menu from inputs. Whichever merges second has to keep the keydown handling. Scope 2 adds a little to that conflict, and its last item is already part of #25498.
