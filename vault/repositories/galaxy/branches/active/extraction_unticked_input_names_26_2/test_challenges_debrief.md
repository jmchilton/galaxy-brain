Run via Claude Opus 5.6.

# Test challenges, after the scope was expanded

There are not too many tests: each of the eight new Vitest tests and the two changed ones covers something no other Vitest test does, so none was dropped. The repeated helpers and fixtures are now shared (`0da557a7fa3`). One notebook test didn't check what it was for, and now does (`2bd6160776b`, `8d66a5bcb1f`).

## Is each Vitest test needed?

I broke the form in 14 ways, one at a time, in a copy, and ran the test file each time.

| What was broken | Tests that failed |
| --- | --- |
| Unchecked inputs count as taken | "numbers the input that is checked or renamed …" only |
| A rename forgets the input's own name | "drops the number of an input that is checked again …" only |
| Step labels don't count as taken | "numbers an input whose name a step label took …" only |
| A rename adds no number, or there is no message | "re-uniquifies …" only (changed, not new) |
| Starring an output keeps the star of its copy | "stars either an output or its copy …" only |
| Starring adds no number, leaves no room for it, or splits an emoji | "shortens a long label …" only |
| The form opens from a notebook without numbering labels | "numbers the labels of outputs …" only |
| The form opens from a notebook with both copies starred | "stars an output that the notebook uses once …" only |
| Inputs are named before the notebook sets the boxes | "gives the name of an input the notebook doesn't use …" only, after the fix below |

Two more breaks, no naming when an input is checked and numbering from the numbered name, failed two or three tests each.

With the form of `release_26.2`, all eight new tests and "re-uniquifies …" fail, each at its own assertion. The other changed test, "disables submit when two exposed outputs share a label …", passes there too: it checks the old rule, which now needs a typed label.

Two of the tests overlap with the browser tests (numbering a checked input, and a starred output). They stay, as decided in the first round, because the browser tests don't run while someone edits the form.

## What changed

- **One rename helper.** Inputs, outputs and steps each had the same lines to open the rename window and confirm a name. `renameVia` replaces them. `card` was defined twice, and is now shared with `selectCard`.
- **Fixtures.** `withOutputs` changes the outputs of a job, and `TOOL_JOB_WITH_COPY` is an output with its copy. Each replaces two hand-made versions.
- **"Gives the name of an input the notebook doesn't use …"** passed with the inputs named before the boxes are set, which is the mistake it is there for. The input that the notebook uses started unchecked, so it was never numbered. It now starts checked.
- **The same test** also passed when the form ignored the notebook, because it then got the history of an earlier test. That would have hidden the change needed when merging with #24225. It now checks the names of both inputs, and fails.

## Setup of two runs on one dataset

It stays in the browser test. `setup_two_independent_cat1_runs` in the mixin uploads new datasets for each run, but the reported problem needs one dataset. No populator does that, and it is four lines around `run_tool`.

No API test is needed: the server didn't change.

## Checks

- The Vitest file passes: 56 tests. prettier and eslint have nothing to report.
- `vue-tsc` was not run on the changed test file, because another row had the machine's lock.

## Changed later

`6eea1ee688d` came after this. It moved the test of long labels to `labels.test.ts`, and added tests of a deleted original, of an output that a notebook starred in an unchecked step, and of which output gets the number. The two files have 62 tests, which pass, and `vue-tsc` has nothing to report.
