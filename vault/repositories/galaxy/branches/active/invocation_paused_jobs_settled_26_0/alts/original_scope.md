# Alt: original scope

[`invocation_paused_jobs_settled_26_0_alt_original_scope`](https://github.com/jmchilton/galaxy/tree/invocation_paused_jobs_settled_26_0_alt_original_scope) at `b0f818a487f`.

It treats a run with only paused jobs left as settled: **Debug**, **Report** and **Export** are available, **Cancel** stays, and the page polls less often. The **Debug** tab stays current when the user resumes or cancels jobs.

The main branch adds that the **Steps** tab and opened steps follow too, and that a mapped step with some deleted jobs says "deleted", not "successful".
