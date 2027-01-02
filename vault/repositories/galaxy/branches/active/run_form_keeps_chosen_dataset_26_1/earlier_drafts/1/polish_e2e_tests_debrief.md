Run via claude-opus-5-6.

The three browser tests now find datasets by id through `navigation.yml`, wait for search results instead of a fixed delay, and share their repeated steps.

STATUS: **not run yet.** They still have to be run with Playwright and with Selenium. Only black, isort, ruff, a compile check and the resolved selectors were checked. Commit `25f62f9991a`, a fixup of `5d3627664ee`.

## What changed

| Where | Change | Why |
| --- | --- | --- |
| `navigation.yml`, `tool_form` | New: `parameter_data_option`, `parameter_data_selected_option`, `parameter_data_search` | They use the `data-option-value` and `data-selected-value` attributes that `FormSelect` already has. They work for workflow inputs and tool steps. |
| `navigation.yml` | Removed three selectors of this branch: `form_element.error`, the XPath `select_option` and `parameter_data_selected_value` | `parameter_error` and the new selectors cover them. |
| `RunsWorkflows` | `workflow_run_choose_dataset` | Opens the input, types the name, waits for the option, clicks it and waits for the choice. |
| `test_workflow_run.py` | `_add_dataset_and_wait_for_option` and `_assert_data_input_error_contains` | Each was needed three times. The second one retries, as the message can change while the form reloads. |
| Tool step test | Adds one more dataset at the end | The choice made after the history switch has to survive a reload. The test ended before that was certain. |
| Screenshots | Added: landing page, rerun, tool step that keeps its dataset | The landing test had none. |

## The delay that was removed

`select_set_value` types, sleeps one second and presses Enter. An older dataset is only found by a search on the server, which starts about 0.7 seconds after typing in the tool step. A slow answer would have made Enter do nothing. The shared helper is unchanged, as many other tests use it.

The tests themselves have no sleeps. `workflow_run_with_name` and `history_panel_create_new` still have theirs from before the branch.

## Not changed

- **Components:** no new DOM attribute and no client change was needed.
- **Visible label:** the landing test and the deleted dataset still check the text "1: older dataset", because users have to see the name.
- **`test_data_options_pinned_via_rerun` and the tool step search test:** they have CSS selectors that the new entries could replace, but they aren't from this branch.
