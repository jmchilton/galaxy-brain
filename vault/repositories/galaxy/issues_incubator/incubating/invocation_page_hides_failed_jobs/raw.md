# The page of a run counts failed jobs as complete

From finding 35 in the Galaxy field guides, [`docs/galaxy-findings.md`](https://github.com/jmchilton/galaxy-field-guides/blob/main/docs/galaxy-findings.md):

A workflow whose last job fails still reads "8 of 8 jobs complete." on the invocation page, as after a run without errors. Only the end of the green bar is red. The finding also says the **Debug** tab stays hidden if an earlier step failed, because the steps after it stay paused.

Run evidence, in the same repository, on 26.2.rc1 in a browser:

- `runs/notebook-to-workflow/2026-12-27-explore-5/findings.md`: one failed heatmap2 job, "8 of 8 jobs complete."
- `runs/sample-sheet-rnaseq/2026-12-27-explore-11/findings.md` and `24-of-24-with-two-failed-jobs.png`: two failed heatmap2 jobs in a subworkflow, "24 of 24 jobs complete.". Also four runs that stopped early, with paused jobs and no **Debug** tab an hour later.
