# Rebase onto the rewritten mapping_axes_model

2026-12-27. Old head `77807fafe07`, new head `833b82695e3` (7 commits) on `mapping_axes_model` `108d7acf0da`. The old head is the fork ref `backup/subworkflow_mapping_pre_axes_rebase_20261227`.

The changes were ported as a whole onto the parent's names and types and then cut into new commits, so range-diff can't match them to the old ones.

## Commits

| Commit | What it does |
|---|---|
| `f8d9a2a25c7` | Editor tests that pin the connection types of mapped subworkflows |
| `1c1a7d8666d` | Every step in a mapped subworkflow starts with the axes of the call. The core change |
| `1e1089cdfe9` | Pass-through outputs get the shape of the map-over |
| `8a6fb892d58` | The `output_mapping` column, its migration, and recovery from it |
| `d19ba491809` | API tests |
| `09c3ff5c8ff` | Longer timeouts for slow framework workflow tests |
| `833b82695e3` | "Callable workflow boundaries" in the collection semantics document |

## What was dropped, merged or rewritten

| Old | Now |
|---|---|
| `b5c5721dae3`, `8357b76f2de`, `34171ee1883`, `70e2ae1e9c5` (axes slice) | Dropped: `mapping_axes_model` |
| `2cf5712cef7`, `adf1054cb7a`, `3c824c6e146` (typing) | Dropped: `collection_matching_typing` |
| `77807fafe07` (prefix shape validation, tests in `test_matching.py`) | Dropped: `BaseTree.refines` and its tests |
| `defb5666c69`, `6ece27c39d8` | Rewritten in `1c1a7d8666d` on frozen axes and bindings |
| `9588503efcf`, `8d71eb6e701`, `ed6a96c8b80` | Merged in `1e1089cdfe9` |
| `02b331d35e1`, `c3cce8d2570` | Merged in `8a6fb892d58`, writing `AxisReference` instead of hand-written JSON |
| `adae6a060d6`, `16a961062b6` | Split over the commits they test |
| `485c68ba354`, `4d38ff04a81` | Squashed in `09c3ff5c8ff` |
| `d6df56743e9`, `367704064c1` | Merged in `833b82695e3`. The parent's "Mapping Axes" section replaces the explanation of an axis |
| `f5660599834` | Folded in |

`when_values_from` and its error message are gone from `mapping_axes.py`, since `nested_in` replaces its only caller.

The migration `8d1f0c7a4b2e` now follows `ee1d1a3bdc65`, the head on `dev`. There is one head.

## Mistakes of the old branch, now fixed

The first three were found with API probes of the ported code, and the old head has the same logic; the old head itself wasn't run. The first two gave wrong results without an error.

- **A step that takes the pair of its execution got every pair.** A subworkflow mapped over 3 pairs, passing its pair to a nested subworkflow, ran 9 jobs instead of the 3 that the parent runs. The planner guessed what an input consumes from the collection type of the enclosing map-over.
- **A step that takes a list whole ran per element.** With an unrelated list of 3 in a call mapped over 2, it ran 6 jobs with one dataset each instead of 2 with all three. (The parent runs 3 with one dataset each.) With lists of different lengths made by an earlier step, it ran once per element, each time with the whole list.
- **`pick_value` ignored inputs that aren't mapped over** in a mapped subworkflow, and the workflow failed. It fails on the parent too.
- **Lost axes after recovery**: a step after an approved pause, and a pass-through output of a nested subworkflow, could be treated as unmapped in a later scheduling round. Found by reading the code and pinned by unit tests. API probes of both pass with the fix; they weren't run without it.

The fix for the first two removes the guessing (`_reserve_outer_structure`, `_consume_outer_structure`, `subworkflow_structure`). An input is now planned from the axis levels it follows (`inherited_input_levels`). That replaces the truthiness checks on the enclosing structure in `map_over.py`. Subworkflows mapped over empty collections still run no jobs and complete.

## Test expectations that changed

- **`subworkflow_map_over_shorter_than_inner_list`** (framework workflow from `collection_matching_typing`): a `list` of 3 became a `list:list` of 2×3. The step maps over an unrelated list in a mapped call. "Callable workflow boundaries" says that is a product, and `test_conditional_subworkflow_independent_child_mapping` already asserted it. The unchanged test was run first and failed only on `list` against `list:list`. The parent branch still has the old expectation, which is right for its planner.
- **`test_map_over.py`**: four unit tests that pinned the parent's rules for fitting `when` values were replaced by tests of the two cases below.

## The two cases the parent deferred

Both conditional cases fail on the parent with "Cannot match the collections a step maps over to the 'when' values of the subworkflow it is in."

| Case | Parent, unconditional | Now |
|---|---|---|
| Step takes a whole inner list, call mapped over the datasets of the nested list ([a0, a1], [b0]), `when` true, false, true | 2 jobs, `list` | 3 executions, `list:list`: a0 and b0 run, a1 is skipped. a0 and a1 get the same list |
| Step maps over an unrelated list of 3, call mapped over 2, `when` true, false | 3 jobs, `list` | 6 executions, `list:list`: the row of the false one is skipped |

"Callable workflow boundaries" settles both: every step has the axes of the call, and its own come after them. No semantics were added.

The empty `list:paired` probe of `collection_matching_typing` completes with no jobs here, with the `is None` line unchanged. It fails on the parent. The empty `list` variant also went from failing to completing. The non-empty `list` variant fails with "Cannot match collection types." on both.

## Tests

| Suite | Parent `108d7acf0da` | Now |
|---|---|---|
| Unit: dataset collections, workflows, tool execution | 756 passed, 2 skipped | 797 passed, 2 skipped |
| API `test_workflows.py`, map-over, `when`, subworkflows, reports | 143 passed | 146 passed |
| API `test_workflow_extraction.py` | 92 passed, 1 skipped | 92 passed, 1 skipped |
| Framework workflows, subworkflow, map, conditional, when, pick_value | 31 passed | 36 passed |
| Integration `test_workflow_scheduling_options.py`, `test_workflow_invocation.py` | 23 passed, 22 skipped | 25 passed, 22 skipped |
| Unit: migrations | not run | 99 passed |
| Client `terminals.test.ts` | not run | 96 passed |
| mypy | 33 errors | the same 33 |

The API and integration suites ran just before the last documentation, fixture and one-line typing edits. Unit, framework and mypy ran on the final commits. ruff, isort, black and flake8 are clean. `.ci/check_mypy_legacy_list.py` can't run in this environment, which lacks type stubs. The other API, Selenium and client suites were not run.

The integration skips need the public Tool Shed, which was unavailable. The unit skips need WorkflowHub (down) and a Dockstore setting.

[Probes](probes/) used for this: copy them to `lib/galaxy_test/api/` and run with `-s`.

## Is the migration needed?

`1e1089cdfe9` recovers the axes of earlier steps by planning them again, without a schema change. With the integration tests of the next commit copied onto it, `test_workflow_scheduling_options.py` passes there too (9 tests, including `test_subworkflow_mapping_axes_survive_scheduling_rounds`). Not covered by that: steps after a pause, which need the next commit to keep their axes, and inner lists of different lengths over several rounds.

## Not fixed

- A `multiple="true"` input with two connections, in a mapped subworkflow, gets the datasets of every execution in each job. The same on the parent.
- A call that takes one `list:list` both by dataset and by inner list fails with "Cannot match collection types." in the outer workflow. The same on the parent. It works for `list:paired`.
- A `ToolRequest` records every mapped input as `linked=True`, and nothing for a step that only has the axes of the call (`_mapped_inputs_from_collection_info`). Inputs of one step can now be on different axes, so the record no longer describes the jobs. Read from the code, not tested.
- An approved pause on an input that has only the inner levels of an axis fails with a message. No workflow that reaches this is known.

The [branch record](index.md#open-questions) has these as questions.

## After the handoff

2026-12-27: fork CI's `test_validate_workflow_tests` failed because nested collections in new `-tests.yml` expectations lacked `class: Collection`. Fixed in the commit that added them, so every SHA here is from after that. The first pushed head was `e999eddcd7a`; only those lines differ. The format check and the 3 affected framework workflows pass; the other results above are from before it.
