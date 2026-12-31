Run via Opus 5.6 at high effort.

# Thermo-nuclear code quality review

Verdict: sound, with no structural problem and no client code to change. The one finding acted on was in the unit tests: three of them wrote out `stepFocus.ts`'s IDs by hand. They are gone, because the browser test covers them (see `test_challenges_debrief.md`).

## Not acted on

- **Handling Escape in `NodeOutput.vue` instead of adding a `leaveMenu` event:** shorter today, but it would probably stop working when merged with #25498.
- **Passing the focus through events or refs instead of looking up IDs:** needs more code in more files.
- **One helper for `assert_focused_text_is` and `assert_focused_label_contains`:** it would pass on either the text or the label, so it would check less.
- **The `else` branch of `toggleChildComponent`:** hard to reach, but it was there before this branch and is now correct.
- **Maximize and minimize lose the focus:** a behaviour change, so it is in `scope_evaluation.md`.

<details>
<summary>Full review</summary>

Reviewed `29eec5165a1` against `release_26.2`, mainly the re-scope's commit. The first round covered the rest, and it still holds up.

### Structure

- **`modules/stepFocus.ts` earns its place.** The step and its settings are far apart in the component tree, and the module is the one place that knows how each finds the other. It is 15 lines with no state.
- **The step's button moves the focus, not the inspector.** The inspector can't tell a keyboard from a mouse, and doesn't change when its step is already open. A watcher on `activeNodeId` would have both problems.
- **No file is near 1,000 lines.** The largest, `Node.vue`, is 567.

### Findings

1. **IDs written out by hand in tests.** `open-step-…` and `step-settings` were repeated in three test files, so renaming one would have broken tests for no reason. *Fixed by dropping those tests.*
2. **`leaveMenu` is a second event beside `closeMenu`.** `NodeOutput.vue` could listen for Escape on `<ConnectionMenu>` itself, which removes the event. But #25498 makes a `Teleport` the root of `ConnectionMenu.vue`, and Vue doesn't pass a parent's listeners through one. Escape would stop working without a merge conflict to show it. This comes from how Vue works; it wasn't tried. *Kept.*
3. **`getElementById` instead of refs.** `NodeInput.vue` could emit an event that `Node.vue` answers. The inspector would still need a route through `Index.vue` and `WorkflowGraph.vue`, so there would be two mechanisms instead of one. `FormRepeat.vue` already uses the same lookup. *Kept.*
4. **Two checks for held keys**, `ignoreRepeat` in `Node.vue` and `onActivationKey` in `ConnectionMenu.vue`. One cancels the browser's click and the other skips an action, so a shared helper would only hide `event.repeat`. *Kept.*
5. **The `readonly` check in `onActivateButton`** isn't strictly needed, because read-only graphs have no settings to find. It states the intent. *Kept.*
6. **Two similar focus assertions in `test_workflow_editor.py`.** `test_aria_connections_menu` checks the menu entry's visible text, and buttons without text need the label. *Kept.*

### Checks

- vitest on `src/components/Workflow` and `src/stores`: 1073 pass.
- `vue-tsc`, Prettier, ruff, black and isort: clean. ESLint: no errors.
- No browser tests were run.

</details>
