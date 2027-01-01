# Re-scope 1

The [scope evaluation](earlier_drafts/1/scope_evaluation.md) recommended one modest expansion. The version before it is kept as [an alt branch](alts/original_scope.md).

**Added**

- **The new output shows in the history, in the place of the failed one** (🎯 #19918), for every rerun that replaces a failed job. It gets the same number. Outputs that belong in a collection of the failed job stay hidden, and so do those that a workflow step hides.
- **The rerun form offers to replace a failed last step:** "Replace the failed job in the workflow run?" Before, the option only showed if other jobs were waiting or the job made a collection.
- **Only the owner of a job is offered the option.** Others were refused after they submitted.
- **A collection always gets the elements of the rerun,** also if a cached job had discovered them, or if the rerun had another input collection.

**Found on the way**

- **The history panel** put the oldest of several items with one number on top, so the failed dataset stayed on screen although it was hidden. Fixed in the client store. The button for the items below now says "Show hidden items with the same number" instead of "Show converted items", because the failed dataset is found there too.

**Left out, against the recommendation**

- **Settings of a mapped-over step on a rerun** (name, tags, datatype). They're still lost, as before this branch. It's separate from linking the run, and better done on its own.

**Checked when the expansion was finished:** 30 API tests (this branch's and the existing ones for reruns) and the client tests passed. The browser test of the whole path then found the problem in the history panel. Which tests fail without the code, and the later browser runs, are in the [test challenges](test_challenges_debrief.md) and the [browser test debrief](polish_e2e_tests_debrief.md).
