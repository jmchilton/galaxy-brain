# Codex review

Run via gpt-6.2-sol at high effort, on `54b54dd75e3`. Its sandbox didn't start, so it worked from the diff and excerpts of the files around it.

Codex had five findings, and all five describe real behavior. I fixed the one that made this branch's change stop halfway.

**Acted on**

- **A rerun with other outputs wasn't followed.** If a changed setting made the rerun produce an extra output, the remap stopped with an error that was only logged: waiting jobs weren't resumed, and the run kept the failed job. Now every output that both jobs have is replaced, and the others are left alone. The same goes for a rerun that lacks an output. Own commit, with a new API test.

**Not acted on**

- **A failed last step that makes only datasets** isn't offered the option on the rerun form. Known from the prepared issue, and a question for the scope evaluation.
- **A completed run keeps the job counts stored at completion.** True, and the same for mapped-over steps. The run's page and its job summary count the jobs as they are now.
- **Jobs waiting for discovered elements of a collection keep the failed ones.** Older behavior: until the rerun is done, nothing can take their place. They stay paused.
- **Two reruns of the same failed job at the same moment** could leave the job of one and the output of the other. Very rare: the form is disabled while it submits.

<details><summary>Findings as reported</summary>

| Severity | Finding | Verdict |
| --- | --- | --- |
| P1 | A failed final workflow step is ineligible for dependency remapping | true, scope |
| P1 | A completed invocation keeps its failed completion summary after a successful rerun | true, older behavior |
| P1 | Enabling an optional output aborts remapping of the unchanged outputs | true, fixed |
| P2 | Replacing a dynamic collection leaves existing consumers bound to its old elements | true, older behavior |
| P2 | Concurrent reruns can leave a workflow step pointing to one job and another job's outputs | true, very rare |

</details>
