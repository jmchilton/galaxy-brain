# Screenshots

Screenshots successfully obtained, with the final code at `57cdf26f113`. All of them show what they should. They're in `screenshots/`, which isn't committed.

The coordinator took them from the last Playwright run and checked them, without a subagent.

## A run with one failed and one paused job

- **`invocation_debug_paused_job.png`:** the **Debug** tab is there, **Report** and **Export** are enabled, and **Cancel** is still shown. The jobs bar says "1 failed, 1 paused, 1 of 2 jobs finished." Only the failed step is listed.
- **`invocation_debug_cancelled_paused_job.png`:** after **Cancel**, the open page lists the other step as "deleted". **Report** and **Export** are disabled, as for every cancelled run.
- **`invocation_steps_resumed_job.png`:** after the failed job was rerun, the open **Steps** tab shows the paused step as "successful". Step 2 still says "failed", and the bar "1 failed". That's the known server problem with its own row.
- **`invocation_diagram_paused_job.png`** and **`invocation_diagram_cancelled_paused_job.png`:** the diagram on the **Overview** tab before and after **Cancel**. It follows the page without its own timer.

## Any run

- **`invocation_steps_view_with_failed_jobs.png`:** an opened step with its jobs, which are now loaded on opening.

## Notes

- The two diagram screenshots come from a temporary test, which I removed.
- In the cancelled run, the history panel still shows the dataset as paused. That's older than this branch. The open draft [#25501](https://github.com/galaxyproject/galaxy/pull/25501) changes what cancelling does to datasets.
