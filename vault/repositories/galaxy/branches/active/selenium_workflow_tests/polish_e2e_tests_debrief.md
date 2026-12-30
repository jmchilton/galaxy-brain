Run via Claude Fable 5.2 at default effort.

# Polish E2E tests debrief

A fresh pass over the branch's E2E tests, hardest on the collection report test and the nested report selectors, found nothing left to polish, so no file changed in this round.

## What was checked

- **Selectors.** No added line uses a raw CSS or DOM selector; the diff against the base adds no `By.CSS_SELECTOR` and no `*_selector(` call. The collection test waits on `invocations.report._.input_collection` and `output_collection`, which build on markers the page already has: the report's `data-description`, the tables' `data-description`, the row's `data-label` and the collection's element id.
- **The four dataset and collection targets.** They repeat a prefix, which `navigation.yml` has no way to share short of one target that takes the element id's prefix as a parameter. Four named targets read better at the call site, so they stay.
- **`invocations.report._`.** Children that use `${_}` only resolve through the `_` target, so the extra `._` in the tests is needed.
- **Shared abstractions.** `_open_report_tab` is the one thing the two Report tab tests share, and it is already a helper. It stays in the test file because nothing outside it opens the Report tab.
- **Sleeps.** No new test or new helper sleeps. The Report tab click needs none: the tab matches on `title="Report"`, which it only has once the invocation is terminal and the tab is enabled.
- **Screenshots.** Each new test takes at least one. I looked at `invocation_report_tab_collections` from this round: it shows the Report tab active, the input list in the inputs table under `input1`, the output list in the outputs table under `wf_output_1`, both as lists of two datasets, and the workflow section below.
- **Decorating the DOM.** The workflow section of the report has no marker for a step, so `test_report_tab` checks the step's name in the section's text. A step marker would be a new attribute on a Markdown element shared with pages, for one text check that is already scoped to the section; I left it.
- **Refactoring the client.** Nothing in these tests calls for it. The `data-step-rebuilding` marker remains out pending its decision.

## Seen in passing

- A collection in the report's tables shows "Loading dataset" while it loads, because the shared history item component uses that message for datasets and collections alike. It is cosmetic and I did not change it.

## Test runs

All under Playwright, one process at a time.

- Both Report tab tests, three times: 2 passed each time.
- `test_workflow_management.py` whole: 16 passed.
- `test_publish_workflow`: 1 passed.
- `test_workflow_run.py -k "custom_invocation_report or images_in_report"`: 2 passed.
- `test_hide_output` and `test_set_parameter_at_runtime`: 2 passed.
- ruff, black and isort pass on the branch's Python files. `git status` in the worktree is clean.
