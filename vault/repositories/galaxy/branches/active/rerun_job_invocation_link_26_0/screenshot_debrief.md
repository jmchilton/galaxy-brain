# Screenshot debrief

Screenshots successfully obtained. They come from the browser run of `test_workflow_rerun.py` at `828bb2a3fe5`. All three are from the new test, and I looked at each.

| Screenshot | Caption | What a PR reader should see |
| --- | --- | --- |
| `tool_form_replace_failed_job_in_workflow_run.png` | The rerun form offers to replace the failed last job of a workflow run | **Replace the failed job in the workflow run?** under Additional Options, switched on. Before, the form had no such option for a last step. |
| `history_panel_replaced_failed_dataset.png` | The rerun's output takes the failed one's place in the history | Dataset 2 is green. The failed one is hidden, and the button with the small 1 shows it below the new one. |
| `invocation_steps_view_with_replaced_failed_job.png` | The workflow run follows the rerun | "1 of 1 jobs complete." and step 2 is successful, with the job state "ok". |

For a PR, crop the first one to the form. The open tooltip in the history comes from the button the test clicked.
