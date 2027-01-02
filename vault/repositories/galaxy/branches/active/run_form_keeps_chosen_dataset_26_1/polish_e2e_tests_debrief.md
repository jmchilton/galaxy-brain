Run via claude-opus-5-6.

The step back to the simple form is now one shared helper, which an existing test uses too instead of an XPath and a fixed delay.

STATUS: **passes.** The three new tests and the changed pagination test were run on the final code, with Playwright and with Selenium.

## What changed

| Where | Change | Why |
| --- | --- | --- |
| `RunsWorkflows` in `framework.py` | New: `workflow_run_switch_to_simple_form` | Clicks `simple_form_button` and waits until the expanded form is gone. Two tests need it. |
| `test_workflow_run_pagination_simplified_form` (not from this branch) | Uses the helper | Replaces the XPath, a one-off delay and the comment that explained why there was no selector. |
| `test_workflow_run_keeps_older_dataset_when_history_changes` | Uses the helper; one comment corrected | The comment said that each form starts on what was chosen in the other. The test chooses only in the simple form, so it shows that the choice survives the way there and back. |
| `test_workflow_run_tool_step_keeps_older_dataset` | Docstring and one comment corrected | The form now remembers a dataset of another history, but doesn't offer it. |

## Checked and left alone

- **New part of the first test:** the two forms use different input names (`0` and `input`), so a wait can't be met by the form that is going away.
- **Landing test, `navigation.yml` and components:** no change needed. The new tests have no delays or CSS selectors of their own, and all take screenshots.
- **Return to the first history:** no browser test checks that the choice comes back. A unit test in `WorkflowRunChosenData.test.ts` covers it for workflow inputs.
- **Older pagination tests:** they still have CSS selectors and delays from before the branch.

## Rerun since then

With Playwright and with Selenium, in `test_workflow_run.py`:

- `test_workflow_run_keeps_older_dataset_when_history_changes`
- `test_workflow_run_pagination_simplified_form`

The other two new tests too.
