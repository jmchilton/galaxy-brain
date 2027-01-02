# The run form fills several inputs with the same dataset

Finding 6 in the Galaxy field guides' [`docs/galaxy-findings.md`](https://github.com/jmchilton/galaxy-field-guides/blob/main/docs/galaxy-findings.md), seen in the browser on 26.2 rc1 (`fe84c387a65`). Run evidence: [`2026-12-26-explore-1`](https://github.com/jmchilton/galaxy-field-guides/blob/main/runs/notebook-to-workflow/2026-12-26-explore-1/findings.md) and [`2026-12-27-explore-2`](https://github.com/jmchilton/galaxy-field-guides/blob/main/runs/notebook-to-workflow/2026-12-27-explore-2/findings.md), with a [picture of the wrong heatmap](https://github.com/jmchilton/galaxy-field-guides/blob/main/runs/notebook-to-workflow/2026-12-27-explore-2/screenshots/both-inputs-as-filled.webp).

- **Steps:** a workflow with two required tabular inputs, in a history with several tabular datasets. Click **Run workflow**.
- **Seen:** both inputs start on the newest dataset, each with a green tick. The run finishes, 8 of 8 jobs. The heatmap shows statistics in place of expression values.
- **Expected by the finding:** an input without an obvious match stays empty, or the form says that two inputs hold the same dataset.
