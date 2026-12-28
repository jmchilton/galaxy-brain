Run via claude-opus-5-6 at high effort.

**Polished; waiting for John's final review and two decisions.** Head `6d75b15e341`, three commits on `release_26.2` `6724495c325`, pushed to the fork.

**Hardening was skipped.** John asked for polishing after being told that the branch wasn't hardened or independently reviewed. There was no test challenge, second-model review, thermo-nuclear review, baseline refactor or scope evaluation.

`release_26.2` has since gained one merge that only touches the Tool Shed, so the branch wasn't rebased.

## What changed

The logic that decides which executions run is the same as on `5bdf40e77b6`.

- **Error message.** It was "Cannot match the collections a step maps over to the 'when' values of the subworkflow it is in." It now says what Galaxy can't decide, and why. The reviewer of #23369 had found that PR's message hard to understand.
- **API test** `test_conditional_subworkflow_step_combining_run_and_skipped_elements_fails`: the message reaches the invocation. It fails on the base with `'scheduled' == 'failed'`.
- **Three unit tests**: an empty mapping, an unrelated shorter list, and an unrelated flat list inside a nested mapping.
- **A leading commit** with the six unit tests that already pass on the base.
- **Wording**: the docstring of `when_values_from` and the commit message say when an unrelated collection is still matched by position. The `doc` of `subworkflow_map_over_shorter_than_inner_list` says that its flat output is today's behavior.

`mapping_axes_model` shares the error message, the docstring and `test_map_over.py`. It needs nothing if it drops its two `when` commits after the merge forward, as planned.

## Checklist

Seven of nine items pass. The other two both wait on the open questions in [index.md](index.md):

- **What the user sees when it fails.** The step's jobs run anyway after the invocation fails. In the API probe, `[[true, false], [true]]` ran both jobs, where the base ran one and skipped one.
- **Which workflows change behavior.** With an empty inner list and differing values, some workflows that gave the right result now fail.

The missing baseline commit and an overclaim in the commit message were also found here, and fixed.

## Strengthening

One round. It led to two of the unit tests, the last rewording of the error message, and these corrections to the description:

- It said that only steps taking a whole inner list can newly fail. A step mapping over an unrelated list inside a nested mapping can too.
- The nested subworkflow bug needs a nested subworkflow that takes none of the mapped data.
- `when` values belonging to executions, the main objection in #23369, is now stated near the top.

## Tests

| Run | Result |
|---|---|
| New API test and 9 framework workflows, final code | 10 passed |
| Unit: workflows, dataset collections, tool execution, final code | 519 passed, 2 skipped |
| Conditional, map-over and subworkflow API tests, 9 framework workflows and 13 probe workflows, before the last edits | 114 passed; the new API test failed because its test data was malformed, since fixed |
| The three new framework workflows on the base | all 3 fail, each at its bug |
| New API test on the base | fails at its first assertion |
| mypy on the changed modules | the same 3 errors as the base, in `sqlalchemy_transport.py` and `notification.py` |
| black, isort and ruff on the changed files | clean |

"Final code" is `43f665734a0`. The head differs from it only in a commit message. mypy ran on the changed files, not as the full `make mypy`, and the formatters ran on the changed files instead of `make format`. The virtualenv is borrowed and slightly older than this base's pins. The rest of the API and framework suites, integration and Selenium are left to fork CI.

## CI

On `5bdf40e77b6` nothing was related to the branch. macOS startup (3.15) never got a runner. "Mulled Unit Tests" failed on 503 responses from `raw.githubusercontent.com` and was green on its second attempt. CI on the final head hadn't finished at hand-off.

## Other findings

- A step that maps over a `list:list` with more outer lists than datasets, such as `[[a], [], [b]]`, fails with a `KeyError` in `precreate_dataset_collection`, with or without a subworkflow. It was reproduced on `release_26.2`, and `dev` has the same line. It isn't part of this branch.
- 10 of the 134 workflows in IWC have a conditional subworkflow. None was shown to hit these bugs.

## Snapshot

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/conditional_subworkflow_map_over_26_2/differential-review/snapshots/20261228T005236Z-polishing-6d75b15e3410.json
  polishing @ 6d75b15e3410 vs origin/release_26.2 (merge-base 6724495c3252)
  since 20261228T005223Z-polishing-43f665734a0f:
    commits: 1 same, 2 rebased, 0 changed, 0 new, 0 dropped
    hunks:   30 carried, 0 changed, 0 new, 0 dropped
```

The "since" compares with a snapshot taken minutes earlier, before the last commit message edit. That was the branch's first snapshot, so all of the branch is new to John.
