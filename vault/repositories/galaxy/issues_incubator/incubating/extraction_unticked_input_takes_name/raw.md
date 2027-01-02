# Workflow extraction: an input that isn't ticked takes the name

Finding 25, "A failed download that was deleted takes the name of a workflow input", in the Galaxy field guides' [`docs/galaxy-findings.md`](https://github.com/jmchilton/galaxy-field-guides/blob/main/docs/galaxy-findings.md). Seen on 26.2.rc1, as far as the list.

- **Evidence:** [`failure.png`](https://github.com/jmchilton/galaxy-field-guides/blob/main/runs/notebook-to-workflow/2026-12-27-replay-15/failure.png) of `2026-12-27-replay-15`.
- **Not tried there:** renaming the good input, extracting from the history without a notebook, and the name in the finished workflow.
- **Suggested there:** give the plain name to a ticked box first, or count only ticked boxes and check again when one is ticked.

[`reproduce.test.ts`](reproduce.test.ts) covers the first two, and the name that the form sends to the server. The [debrief](debrief.md) has the results.
