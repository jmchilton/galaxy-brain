Run via Claude Fable 5.2 at default effort.

# Thermo-nuclear code quality review (second round)

I acted on two of the review's findings: the editor's "wait until there are unsaved changes" now has one definition in `NavigatesGalaxy` where it had two, and `_workflow_card_action` no longer returns a card that nobody reads. Both were folded into the helper commits they belong to. The remaining points were left alone for the reasons below.

Reviewed `git diff bdcf3575aba...HEAD` at `ecc08b84f00` (16 commits). The branch is still 16 commits, now ending at `7a2637354f2`; the order and the subjects did not change. Nothing was pushed.

What changed:

- **`workflow_editor_wait_for_changes(wait_type=UX_TRANSITION)`** is new in `lib/galaxy/selenium/navigates_galaxy.py`. `assert_workflow_has_changes_and_save` is now that wait followed by `workflow_editor_click_save`. The private `_wait_for_unsaved_changes` in `test_workflow_editor.py` is gone, and its two calls in `test_undo_subworkflow_upgrade` use the shared wait with the long timeout they had before, followed by `workflow_editor_click_save`. This is in the commit "Wait for the workflow editor's save to finish instead of sleeping" (`863a0532812`), whose message now says so.
- **`_workflow_card_action` returns nothing.** Its returned card had one reader, `workflow_delete_by_name`, which moved onto `_with_workflow_card`. The helper is now a single call with a lambda. This is in the commit "Find and click a workflow card's Delete item inside the card retry" (`550dac22201`), the commit that removed the last reader.

Not acted on:

- **The save-then-edit order in `test_set_parameter_at_runtime` stays in the test.** The wait itself is already shared: it is the wait for Save to enable inside `assert_workflow_has_changes_and_save`. What is in the test is only the choice to save once before the edit, so that Save enabling again can only mean the step was rebuilt. A helper cannot supply that after the fact, because it depends on the editor having nothing to save before the edit. The comment in the test says this.
- **`save_after_node_form_changes` and the other sleeps before a save stay.** Eleven existing tests use that sleep. They could move to the save-then-edit order, or to the proposed step-rebuilding marker, which is waiting on a decision. Either is a change to existing tests outside this branch; listed as a scope idea.
- **The six report selectors repeat `[data-description="invocation report"]`.** A nested `report` component with `${_}` would say it once. The `invocations` component is a flat list, and its neighbours (the pager, the graph, the expanded step modal) repeat their prefix the same way, so the new ones match what is there.
- **`workflow_editor_set_output_hidden` picks its two targets from a dict keyed by `hidden`.** A pair of named variables would read a little more plainly. The first round arrived at this form on purpose, and the helper is four lines.
- **`assert_workflow_has_changes_and_save` reads the button's class in a lambda** where a `save_button_enabled` selector could do it. The lambda gives a failure message that says what was expected, and other tests read `g-disabled` from the same button.
- **`lib/galaxy/selenium/navigates_galaxy.py` is 4,392 lines** (4,332 at the base). It was far past the size rule before the branch, and splitting it is not this branch's work.
- **Helpers used by one test stay in that test's commit** (`workflow_card_download_href`, `workflow_editor_set_output_hidden`, `workflow_editor_set_runtime_value`).
- **Selenium backend not run.** The host has no chromedriver.

No product bug found.

Checks after the change, all under Playwright against the running servers:

| Run | Result |
|---|---|
| `test_workflow_editor.py::TestWorkflowEditor::test_undo_subworkflow_upgrade` | 1 passed |
| `test_workflow_management.py` (whole file) | 16 passed |
| `test_publish_workflow`, `test_published_workflows.py`, `test_report_tab` | 6 passed |
| `test_workflow_run.py -k "custom_invocation_report or images_in_report"` | 2 passed |
| `test_workflow_editor.py`, all 84 tests in seven chunks of 12 (includes `test_hide_output` and `test_set_parameter_at_runtime`) | 84 passed |
| `test/unit/selenium/test_workflow_index.py` | 1 passed |

ruff, black and isort pass on the two changed files. mypy reports nothing new on the changed lines. After the runs, two commit messages were reworded; the tree did not change (`git diff` between the tested head and the final head is empty).

<details>
<summary>Full review</summary>

## 1. Two definitions of "the editor has unsaved changes" (acted on)

The branch changed `assert_workflow_has_changes_and_save` from a retried assertion into a wait: Save is visible, then `_wait_on(lambda: not save_button.has_class("g-disabled"), ...)`. `test_workflow_editor.py` already had `_wait_for_unsaved_changes`, with the same lambda on the same button, and `test_undo_subworkflow_upgrade` called it immediately before `assert_workflow_has_changes_and_save`, twice. So the shared layer reimplemented a wait that a test file owned, and that test then waited for the same thing twice in a row with two timeouts.

The canonical home is `NavigatesGalaxy`, next to `workflow_editor_click_save`. The wait takes a `wait_type` because the two users differ only in how long they allow: five seconds after an ordinary edit, and the job-completion wait after an auto layout or an undone sub-workflow upgrade. I kept the long timeout for that test and did not shorten it to make the parameter go away.

## 2. `_workflow_card_action` returned a card nobody used (acted on)

After `workflow_delete_by_name` moved onto `_with_workflow_card`, the four remaining callers of `_workflow_card_action` (edit, view, bookmark, run) all ignore its result. The inner `click_action` function existed only to return the card, and the docstring still promised it. With the return gone the helper is one line over `_with_workflow_card`, which is what it should be: the common case of "click this target on the card".

## 3. Is `workflow_delete_by_name` in the right shape on `_with_workflow_card`? (no change)

Yes. Opening the menu and clicking its item both need the card, and the card can be replaced while the list reloads, so both belong inside the retried callback. The check that the Delete item is not already displayed is what makes the callback safe to run twice. The commit message is honest that a timeout while the menu opens is not retried.

## 4. `_with_workflow_card` and its callers (no change)

Three callbacks use it: click a target, click Delete through the menu, and read the Download link. Each does `card.find_element(*target.element_locator)`; that is the existing idiom for a lookup inside an element and not worth another layer. `workflow_search_term` is a pure function with a unit test, and it is used in exactly one place.

## 5. The save helpers (no change beyond finding 1)

`workflow_editor_click_save` clicks and waits on `save_button_idle`. `assert_workflow_has_changes_and_save` and `workflow_create_new` go through it. `_download_current_workflow` lost its ten-second sleep; I checked each caller, and every one follows a waited save or reads a workflow that was not edited.

## 6. The wait in `test_set_parameter_at_runtime` (no change)

The test saves the layout, makes the parameter a runtime value, and saves again. The second `assert_workflow_has_changes_and_save` waits for Save to enable, which the editor does only after `onSetData` has the rebuilt step back from the server and updates it. That replaces the one-second sleep of `save_after_node_form_changes` with a condition. The wait is the shared one; only the ordering is local, and the two-line comment explains it. I looked for a way to offer the ordering as a helper and did not find one that is smaller than the two calls it would wrap.

## 7. The new selectors (no change)

- `invocations.report`, `report_table`, `report_component`, `report_input_dataset`, `report_output_dataset` and `report_workflow` are all rooted at the new `data-description="invocation report"`. The input and output ones go through the existing `input table` and `output table` descriptions and the dataset's id, so they do not depend on layout or text. They sit together between `invocation_tab` and `invocation_details_tab`. The flat, prefixed style matches the rest of the component.
- `workflows.published_tab_active` sits under `published_tab`, and `published_owner_badge` sits with the other card selectors and takes the workflow id.
- `workflow_editor.node.output_visible_toggle` and `output_hidden_toggle` follow `workflow_output_toggle_active` and use `${_}` as their neighbours do. `parameter_field` follows `connect_icon` and `collapse_icon` and uses the same form-element root.
- `save_button_idle` sits under `save_button`.

No stock tour uses any selector the branch changed.

## 8. Tests (no change)

`test_report_tab` uses the retried-assertion idiom the rest of its file uses. `test_download` checks the link and the response's disposition without downloading through the browser. The two name tests state in a comment which search behaviour they pin. `test_publish_workflow` waits for the API to report the workflow published before it opens the list.

## 9. Commit shape (no change)

Nine helper, refactor and test-hook commits, then seven one-test commits. Each fold went into the commit that introduced the code it touches. `navigates_galaxy.py` compiles at every commit. See [baseline_refactor.md](baseline_refactor.md).

## 10. File size

`navigates_galaxy.py` grows by 60 lines on a file that was already 4,332. No file crosses 1,000 lines because of the branch.

</details>
