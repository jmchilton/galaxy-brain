# Review debrief

Run via Opus 5.6 at high effort.

Acted on every finding but one nit.

Fixed:
- Put `@retry_assertion_during_transitions` back on `assert_workflow_has_changes_and_save`; moving `tab_to` had taken it. All three branches had the slip.
- Read-only graphs say "Select step", because activating a step doesn't open anything in the run and published graphs.
- Read-only graphs no longer offer Connect output. That was there before this branch.
- Dropped the repeated half of the tool recommendations test in `Node.test.ts`, which the next test covers.

Not acted on:
- `exact` is unused in `tab_to` here: kept, so the helper is the same on all three branches.

Possible follow-up: opening a step leaves the focus on the step, and closing the inspector doesn't return it.

<details>
<summary>Full review</summary>

**Verdict: good to go after one small label fix.** The approach is sound, and I found no bug in the editor's keyboard behaviour. I started on e4222b7e902; HEAD was amended to 1bb89357859 while I was reviewing. The two differ only by the decorator fix under "Already fixed".

## Real issue (minor)

**`client/src/components/Workflow/Editor/Node.vue:21`: "Open step N" is wrong in two of the three read-only views.** The button does something in each view, and the same thing a mouse click does:

| View | What activating a step does | "Open" right? |
|---|---|---|
| Editor | Opens the inspector | Yes |
| Invocation graph | Shows the step card below the graph | Yes |
| Run graph | Highlights the step; for an input, also scrolls the form to it | No |
| Published / embedded workflow | Only highlights the step and dims unrelated ones (`WorkflowPublished.vue` never reads `activeNodeId`) | No, a screen reader user is promised something that never opens |

- **Keep the button there.** It matches the mouse.
- **Suggested fix:** use `readonly ? "Select step" : "Open step"` for the label. "Select" also fits the invocation graph.
- **Don't key it on `isInvocation`.** `WorkflowGraph.vue` turns that prop off for the active step when "Show Connections" is on, so the label would flip.

## Already fixed (check the pushed copies)

In e4222b7e902, `tab_to` was inserted under `@retry_assertion_during_transitions`. That took the retry away from `assert_workflow_has_changes_and_save`, which `test_workflow_editor.py` calls 39 times.
- The local heads of all three #25631 branches now have it right: this one, `issue_25631_keyboard_notebook_cell_26_2` and `issue_25631_keyboard_wizard_cards`.
- I didn't check whether the amended commits were pushed. The other two had been pushed with the bug.

## Nits

- **`Node.test.ts`, "keeps Enter on the tool recommendations button...":** the check that matters is as strong as before, and still fails if a bubbling Enter handler returns. The changed second half now only repeats the next test ("has a button before its other controls..."). Drop that half, or fold the recommendations button into "isn't activated by Enter on the controls inside it".
- **`tab_to`:** nothing on this branch uses `exact`. That's fine if it is there to match the sibling branches. Its docstring is hard to parse.

## Checked, no problem found (from code unless noted)

- **Removed keyup handlers:** the header and body can't take focus, so they only ran for Enter bubbling up from a control inside the step. The one path lost is the accidental workaround (Enter on an inner control also opened the step), which the button replaces.
- **Held keys:** repeats of the Enter that opened the menu are ignored. Space opens the menu on release, so it can't trigger an entry.
- **Focus in the menu:** an entry's key doesn't depend on whether it is connected, so focus should stay on it after a toggle. The menu stays open after a toggle and closes when focus leaves it, as before.
- **Focus after opening a step:** it stays on the step's button.
- **Global shortcuts:** the canvas only has Ctrl/Cmd combinations (undo, redo, toolbar). There are no Space, Delete or arrow shortcuts to clash with, and `prevent` on Space stops page scrolling.
- **Mouse:** `pointer-events: none` keeps click, drag, shift-click and double-click going to the header and body.
- **Selectors:** the node selectors in `navigation.yml` use classes or attributes. I found none there or in `lib/galaxy_test` that take a node's first button.
- **Reuse:** a clickable `GCard` on this branch puts `role="button"` on the whole card, which is wrong for a step that contains buttons. A plain button is reasonable.
- **New tests:** by reading, the new menu tests and "isn't activated by Enter..." would fail on the old code. I didn't run them against it.
- **Ran:** vitest on `src/components/Workflow` and `src/stores` (117 files, 1069 tests, all pass); eslint on the changed Vue files and the editor tests (0 errors); ruff on the two Python files (clean).

## Already there before this branch, possible follow-ups

- Opening a step doesn't move focus to the inspector, which comes after every step in tab order. Nothing in `NodeInspector.vue` or `Index.vue` restores focus when it closes. Keyboard users can now reach both cases.
- "Connect output" is also rendered in read-only graphs, and its menu has no read-only check, so it can change the connections shown there.

## Not checked

Real browser behaviour: the look of the focus ring, focus after a toggle, screen reader output, and the new Selenium test. I ran no E2E tests, as you asked. No security findings.

</details>
