Run via Claude Fable 5.2 (claude-fable-5-2) at an effort level not visible to me.

# Thermo-nuclear code quality review

I acted on all five structural findings: the card lookup lost its "has the search filtered yet" rule, the two card helpers share one search-wait-retry, the editor's three save helpers wait for the save instead of sleeping, the editor tests read saved steps through one helper, and the output toggle helper lost its swap. Two smaller points were left alone.

Reviewed `git diff bdcf3575aba...HEAD` at `0a24c6d7bec` (eight commits). The result is fifteen commits, described in [baseline_refactor.md](baseline_refactor.md). Nothing was pushed.

Not acted on:
- **`save_after_node_form_changes` keeps its sleep.** That sleep comes before the save. It waits for the `build_module` request a node form change starts, which leaves no marker in the page. The saved-wait cannot replace it. The same goes for the `UX_RENDER` sleeps about fifteen editor tests put in front of a save.
- **The unit test of `workflow_search_term` stays.** The test challenge recommended dropping it and left that to the coordinator. The function did not change, so I left the test as it was.
- **The two `test_workflow_run.py` report tests still wait on a raw `.markdown-component`.** They could use `invocations.report_component`. They are existing tests outside the branch; listed as a scope idea.
- **`workflow_search_term` splits on every colon.** A name like `a: b: c` is searched by its longest part only. A quoted search would be more exact, but the helper only has to get the card listed, and the card is then matched on its whole title.
- **Selenium backend not run.** The host has no chromedriver.

No product bug found.

<details>
<summary>Full review</summary>

## 1. `_workflow_card_named` carried a rule it did not need (acted on)

The branch's version had four outcomes:

1. exactly one card titled `name`: take it;
2. some listed title lacks the search term: wait;
3. the list is filtered: take the first card titled `name`;
4. the list is filtered and holds one card whose title contains every colon-separated part of `name`: take it.

Rules 1 and 3 are one rule. The search keeps the list's order, so the first card titled `name` is the same card before and after the list is filtered. Waiting for the filter when there are two such cards bought nothing, and with a name of short words (which the server never filters on) it timed out.

Rule 2 then only guards rule 4, and rule 4 implies it: if the list holds one card and its title contains `name`, every listed title contains the search term. And "contains every colon-separated part" is looser than `dev`'s "contains `name`" for no reason; Codex's `Final: QC summary` / `Draft: QC summary` case is rejected by plain containment too.

So the method is now two rules, and its only difference from `dev` is that an exact title no longer waits for the filter:

```python
if name in titles:
    return cards[titles.index(name)]
if len(cards) == 1 and name.lower() in titles[0].lower():
    return cards[0]
return None
```

The docstring says that, and why the list may never be filtered. The earlier docstring described the four outcomes in one sentence that was hard to check against the code.

This also fixed the commit order. On the old branch the colon commit came first and, on its own, could pick the wrong card (the Codex note). The exact-title commit now comes first, and the colon commit only changes what is typed into the search box.

## 2. Two helpers repeated search, wait and retry (acted on)

`_workflow_card_action` and `workflow_card_download_href` each called `_workflow_index_search_for_name`, then wrapped `_wait_for_workflow_card_named` in `retry_call_during_transitions`. The two private helpers existed only to be called in that order by both.

There is now one `_with_workflow_card(name, use, tab=None)`. It searches, waits for the card and returns `use(card)`, all under one retry. `_workflow_card_action` passes a function that clicks; `workflow_card_download_href` passes one that reads the href. `_workflow_index_search_for_name` and `_wait_for_workflow_card_named` are gone. A later helper that reads something else from a card needs only its own three lines.

## 3. Three save helpers, three sleeps (acted on)

`dev` saves from a test in three ways:

| Helper | After the click |
|---|---|
| `assert_workflow_has_changes_and_save` (`framework.py`) | sleeps 1 s |
| `workflow_create_new` (`navigates_galaxy.py`), an inline copy of the above | sleeps 1 s |
| `workflow_editor_click_save` | sleeps 10 s |

and `_download_current_workflow` in the editor tests sleeps another 10 s before reading the workflow back. The branch added a fourth idea beside these, `workflow_editor_wait_for_saved`, used only by its own two tests.

The branch's wait was "Save button disabled and not loading". That is wrong for the general case: after a save that leaves state-upgrade messages the editor keeps `hasChanges` true, so the button stays enabled (`test_editor_tool_upgrade_message` does this). The signal that holds everywhere is the `data-loading` attribute alone. `saveOrCreate` reaches `loadingWorkflow.value = true` before its first `await`, so the attribute is rendered by the time the click returns to the test, and it is removed in `onSave`'s and `onCreate`'s `finally`, after the saved workflow is loaded back.

Now:

- `workflow_editor_click_save` clicks and waits for `workflow_editor.save_button_idle` (`#workflow-save-button:not([data-loading])`).
- `assert_workflow_has_changes_and_save` moved to `NavigatesGalaxy`, waits for the button to enable (it retried an assertion before) and calls `workflow_editor_click_save`.
- `workflow_create_new` calls `assert_workflow_has_changes_and_save` in place of its copy.
- `_download_current_workflow` lost its sleep; every caller reads after one of the helpers above, or reads a workflow that was not edited.
- `workflow_editor_wait_for_saved` and the `save_button_disabled` target are gone, and the two new tests no longer call anything after saving.

This is its own commit ahead of the tests, with the `data-loading` hook. Results are under Checks.

## 4. Saved steps by label, six times (acted on)

The two new editor tests each looked the workflow up by name and built a label-to-step dict, the second a copy of a block four `dev` tests already had. `_saved_steps_by_label()` now sits beside `_saved_step_connections_by_label()` and uses `_download_current_workflow()`. The four `dev` tests use it (a refactor commit ahead of the tests), and so do the two new ones. `test_hide_output` lost its local `cat_post_job_actions` closure.

## 5. `workflow_editor_set_output_hidden` swapped two variables (acted on)

```python
wanted, other = target.output_hidden_toggle, target.output_visible_toggle
if not hidden:
    wanted, other = other, wanted
```

became a two-entry dict indexed by `hidden` and `not hidden`. Same behaviour, no reassignment to follow.

## Looked at, nothing to change

- **`workflow_search_term`.** A pure function at module level beside `galaxy_url`. Its docstring is accurate. It is called in one place now.
- **`workflow_editor_set_runtime_value`.** Opens the form, and clicks the caret only when the field is still shown, so it is safe to call twice. It reuses `collapse_icon` and adds one sibling target.
- **File size.** `navigates_galaxy.py` was 4332 lines on `dev` and is 4386. It was far past 1000 before the branch; the net growth is the three new helpers.
- **Branching.** The branch adds no conditional to an existing flow. It removes one (`_workflow_card_named`'s filter check) and a duplicated block (`workflow_create_new`).
- **Selectors.** Every new target is an id, a stable class or a `data-` attribute. No stock tour uses a selector the branch changes.
- **Sibling branch.** None of the regions `selenium_upload_history_tests` changes in `navigates_galaxy.py` or `navigation.yml` is touched. `share_unshare_with_user` is untouched.

## Scope ideas, not implemented

- Move `test_execution_with_custom_invocation_report` and `test_execution_with_images_in_report` onto `invocations.report_component`.
- Give the editor a marker while a step rebuild (`build_module`) is pending, the way `data-loading` marks a save. That would let `save_after_node_form_changes` and about fifteen `UX_RENDER` sleeps before a save go. It needs a little more than a selector in the client, so it is a decision for the coordinator.
- `open_in_workflow_editor` and `workflow_editor_dismiss_state_upgrade_modal` each sleep one second per editor test; both look replaceable by waits.

## Checks

All under Playwright, headless, against this worktree's Galaxy and Vite, one process at a time, at the new head `b198d821172`:

| Run | Result |
|---|---|
| `test_workflow_editor.py`, all 84 tests in seven chunks of 12 | 84 passed, 2027 s in total (2653 s for the same file before the save wait) |
| `test_workflow_management.py`, whole file | 16 passed |
| `test_workflow_sharing.py::test_publish_workflow`, `test_published_workflows.py`, `test_workflow_invocation_details.py::test_report_tab` | 6 passed |
| Other users of `workflow_create_new` and `workflow_editor_click_save`: `test_workflow_editor_undo_redo.py`, `test_edam_tool_panel_views.py`, `test_workflow_run.py::test_collection_input_sample_sheet_chipseq_example_from_uris`, `::test_expanded_execution_of_simple_workflow` | 5 passed |
| `test/unit/selenium/test_workflow_index.py` | 1 passed |

Runs of the helper commits on their own are in [baseline_refactor.md](baseline_refactor.md).

- The editor file was run once in full with the save wait, plus two eight-test samples earlier. It was not repeated to look for flakiness.
- Not run: `test/integration_selenium/test_workflow_repository_tool_update.py`, which calls `assert_workflow_has_changes_and_save` twice. It needs its own Galaxy server, which this host's limits rule out. Fork CI will run it.
- Not run: the rest of `test_workflow_sharing.py` (the known hang in `test_unsharing_workflow`) and of `test_workflow_run.py`; nothing they use changed beyond the card lookup, which the management file covers.
- `ruff check`, `black --check` and `isort --check` pass on the changed Python files, and `prettier --check` on the three client files. `mypy` on the changed files reports two more "Returning Any" than the base in `navigates_galaxy.py`, both from the return annotation `_workflow_card_named` gained (`.all()` is untyped); the rest of the difference is unannotated test functions like their neighbours.
- The working tree is clean and on the branch head. I started no server and left none of my processes running.

</details>
