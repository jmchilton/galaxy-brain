Run via Opus 5.6 at high effort.

# Test challenges debrief

Dropped the four unit cases that `test_open_step_and_connection_menu_with_enter` repeats in a real browser. The rest stay, because that test can't cover them.

## Dropped

All four came with the re-scope. Each checked where the focus goes, against stand-in elements with hand-written IDs.

| Dropped unit case | What the browser test does instead |
|---|---|
| `Node.test.ts`: opening gives the settings the focus | Presses Enter on the step's button, then checks the focus is on "Settings of step 2: first_cat" |
| `NodeInspector.missingTool.test.ts`: closing gives the step's button the focus | Presses Enter on close, then checks the focus is on "Open step 2: first_cat" |
| `NodeInput.test.ts` (new file, removed): the disconnect button's name and where the focus goes | Tabs to "Disconnect Concatenate Dataset", presses Enter, then checks the connection is gone and the focus is on the step's button |
| `NodeOutput.test.ts`: Escape closes the menu | Checks the focus is back on Connect output, then that Enter opens the menu again, which it only does if the menu had closed |

**The browser test is now the only check of where the focus goes.** It hasn't been run since its last correction.

`NodeOutput.test.ts` no longer attaches to the document or unmounts after each case; only the Escape case needed that.

## Kept

- **Repeats of a held key** (`Node.test.ts`, `NodeOutput.test.ts`): the browser drivers' key presses don't repeat.
- **Read-only graphs:** the "Select step" label, and no Connect output.
- **"is activated by its first button", editor case:** overlaps the browser test, but only it checks that the button comes before the step's other controls.
- **"isn't activated by Enter on Duplicate":** the browser test only presses Enter on controls in the step's body, not its header.
- **Steps with no label or an empty one in the connection menu:** the browser test's steps have labels.

## Checks

- With the base's `Node.vue`, `NodeOutput.vue` and `ConnectionMenu.vue`, all 9 new unit cases fail. Eight fail at an assertion; the read-only button case fails because there is no button to find.
- vitest on `src/components/Workflow` and `src/stores`: 1073 pass. `vue-tsc` and Prettier are clean, and ESLint gives no errors.
- From reading, the browser test fails on the base at the focused menu entry's text, because the Enter that opens the menu also removes the connection.
- No API or integration test applies.
