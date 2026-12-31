Run via Opus 5.6 at high effort.

# Thermo-nuclear code quality review

Verdict: sound, no structural problem. Two findings acted on, both small; four left alone.

## Acted on

- `ConnectionMenu.vue`: the two keydown handlers for Enter and Space are one, `@keydown.enter.space.prevent`, as `WorkflowIndicators.vue` does it.
- `test_workflow_editor.py`: `assert_focused_text_is` had one caller, while `test_aria_connections_menu` just above made the same check by hand three times. Those three now use it, so they also retry. This is its own commit, before the fixes (see `baseline_refactor.md`).

## Not acted on

- **Real `<button>`s for the menu entries:** wouldn't remove the key handling. A held Enter clicks a button again and again, so the repeat check has to stay.
- **"Open" or "Select" in the step button's label depends on `readonly`:** the graph doesn't know what its parent does with an activated step. One condition is cheaper than a new prop through `WorkflowGraph.vue`.
- **`toggleChildComponent` in `NodeOutput.vue` focuses an element that can't take the focus:** there before this branch, and part of the recommended scope expansion (see `scope_evaluation.md`).
- **`test_workflow_editor.py` is over 2,500 lines:** it was before this branch, which adds about 30. Splitting it doesn't belong in a release branch.

<details>
<summary>Full review</summary>

Reviewed `14e4e0eba4d` against `release_26.2`.

### Structure

- **The step's button is the right shape.** It replaces two Enter handlers and the special case for the recommendations button (`onHeaderEnter`), so `Node.vue` has fewer key paths than before. It reuses `makeActive`, the function the mouse path ends in.
- **`pointer-events: none` on the button** keeps the mouse's click, drag, double-click and Shift+click logic untouched. The alternative, making the header a button, would nest buttons.
- **`v-if="!readonly"` on Connect output** follows the `readonly` checks already in that component.
- **No file crosses 1,000 lines.** `Node.vue` is 549 and `NodeOutput.vue` 519.

### Findings

1. **Duplicate handlers in `ConnectionMenu.vue`.** Two lines differ only in the key. Vue's key modifiers can be combined, and the repo already does so. *Fixed.*
2. **Helper with one caller beside three copies of its body.** `assert_focused_text_is` is worth having only if the existing test uses it too. *Fixed.*
3. **`onActivationKey` is a small wrapper around `toggleConnection`.** It earns its place: the reason for the repeat check needs one comment in one spot. No shared helper for this exists in the client: the only other `event.repeat` checks are the command palette's own shortcuts. *Kept.*
4. **The ESLint comments in `Node.vue` now also turn off `click-events-have-key-events`.** Correct for activating a step, which the button covers. For Shift+click, which adds a step to the selection, the rule has a point: there is no keyboard equivalent. *Kept; see `scope_evaluation.md`.*
5. **The label's condition on `readonly`.** See "Not acted on".

### Checks after the changes

- `src/components/Workflow/Editor` vitest: 409 pass. `vue-tsc` and ESLint: no errors.
- ruff, black and isort: clean.
- The two browser tests that touch the changed lines were not run:
  - `lib/galaxy_test/selenium/test_workflow_editor.py::TestWorkflowEditor::test_aria_connections_menu`
  - `lib/galaxy_test/selenium/test_workflow_editor.py::TestWorkflowEditor::test_open_step_and_connection_menu_with_enter`

</details>
