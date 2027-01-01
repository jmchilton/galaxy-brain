# The page of a run has no Debug tab when jobs are paused

The second half of finding 35 in the Galaxy field guides, [`docs/galaxy-findings.md`](https://github.com/jmchilton/galaxy-field-guides/blob/main/docs/galaxy-findings.md):

If a job fails and later steps wait for it, those stay paused. The **Debug** tab then never comes, because it waits until no job is new, waiting, running or paused. The finding suggests: "Show **Debug** also if the only jobs left are paused."

Run evidence, in the same repository, on 26.2.rc1 in a browser: `runs/sample-sheet-rnaseq/2026-12-27-explore-11/findings.md`, "The end of a run". Four runs that had stopped early had no **Debug** tab, also an hour later.

The other half of the finding is [`invocation_page_hides_failed_jobs`](../invocation_page_hides_failed_jobs/index.md), whose debrief split this off.
