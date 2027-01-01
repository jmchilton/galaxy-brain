# Alt: after the first expansion

[`invocation_paused_jobs_settled_26_0_alt_first_rescope`](https://github.com/jmchilton/galaxy/tree/invocation_paused_jobs_settled_26_0_alt_first_rescope) at `a30e1e63be2`.

With only paused jobs left, the page is settled, and the **Steps** tab, opened steps and the **Debug** tab follow when the user resumes or cancels jobs. It went through the whole second hardening round, except the last checks and the screenshots.

The main branch adds two commits. They change every run, not only those with paused jobs:

- A mapped step that still has jobs to run says "queued", not "successful".
- The **Steps** tab loads a step's details only when the step is opened.
