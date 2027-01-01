# Original scope

Branch `rerun_job_invocation_link_26_0_alt_original_scope`, head `0d345ac7042`.

Only the link between a workflow run and the rerun of a failed job, as in the prepared issue, with three fixes to the code around it: all output collections are repaired, a rerun with other outputs is followed, and a rerun that can't take the failed job's place is refused.

What the main branch adds:

- The output of the rerun shows in the history, in the place of the failed one (🎯 #19918). Here it stays hidden.
- The rerun form offers to replace the failed last step of a workflow run. Here that only works through the API.
- If the rerun has other collection elements than the failed job, the collection gets all of them. Here it can keep failed ones.

Use it if the changes to the history or the form are unwanted in a release branch. It has no client changes.
