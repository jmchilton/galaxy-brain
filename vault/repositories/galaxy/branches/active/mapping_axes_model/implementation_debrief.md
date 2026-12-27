# Rebase onto collection_matching_typing and clarity pass

2026-12-27. Old head `3be5917ecf9` (9 commits), new head `108d7acf0da` (5 commits) on `collection_matching_typing` `1fcd0d181c0`. The old head is kept on the fork as `backup/mapping_axes_model_pre_typing_rebase_20261227`.

The work had two stages: a rebase that kept the old commits, compared with range-diff, then a rewrite of the result as new commits. Range-diff can't match the new commits to the old ones, so the tables below account for both stages.

## Commits

| Commit | What it does |
|---|---|
| `d0a32fecb2b` | Bug fix: each execution of a mapped step gets its own `when` value |
| `d8221aaa473` | Bug fix: a step's `when` values no longer leak to its siblings |
| `72ef0f663d0` | The axes model, its module documentation and a "Mapping Axes" section in the collection semantics document |
| `22dd5af308c` | Axis identities, nesting a plan in another, refining an axis. No callers yet |
| `108d7acf0da` | JSON form of an axis identity. No callers yet |

## The failing API test

`test_invocation_double_map_over` failed because of `3be5917ecf9`. That commit expected inherited `when` values to be one per *outermost element*. A subworkflow produces one per *execution*. For a `list:list` with 1 outer and 3 inner elements it got 3 values where it wanted 1 and raised, even though nothing in the test is conditional.

`dev` has the same mismatch, but reads the wrong value or runs off the end of the list instead of checking. So the fix is a bug fix for `dev` as well, and comes first. The test is unchanged.

| Subworkflow mapped over → step inside | `dev`'s behavior on the parent | Old branch | Now |
|---|---|---|---|
| `list:list`, `when` true, false, false, true over 2×2 → same | first inner list runs, second is skipped | fails | right datasets run |
| `list` of 2, unconditional → unrelated `list` of 3 | `IndexError` | fails | runs 3 times |
| `list` of 3, unconditional → unrelated `list` of 2 | runs | fails | runs |
| `list:list`, `when` values differ inside an inner list → step that takes the whole inner list | uses an unrelated value | fails | fails with a message |
| `list` of 3, `when` values differ → unrelated `list` of 2 | matches by position | fails | matches by position |

The second fix was found while reading: a step without mapped inputs uses the subworkflow's own `collection_info` object, and `SubWorkflowModule` wrote its `when` values onto it. Skipping a nested subworkflow then skipped unrelated steps scheduled after it.

## What the rebase dropped

- `f8ed2436aeb` and most of `ca0ab3e0f03` and `d3d4492bbce`: typing that `collection_matching_typing` already does. The parent's version was used throughout, including `structure` never being `None`.
- `unlinked_structures` and `unlinked_collections`: replaced by the axes.
- The `structure_of` test helper, the skips for nameless inputs in `modules.py`, and the `mypy.ini` edits: the parent covers them.

The truthiness checks in `map_over.py` and the `is None` line in `matching.py` are as on the parent.

## What the clarity pass changed

The old branch put everything in `matching.py`: matching, the axes, conditions over subsets of axes, tuple-encoded identities and 200 lines of hand-written JSON checks. Now:

- `mapping_axes.py` holds the model and explains it from scratch. `matching.py` only matches collections; `MatchingCollections` extends `MappingPlan`.
- `mapping_axis_ids.py` holds identities and their JSON form, as Pydantic models.
- `structure.py` describes shape only. `when` values are no longer on trees.
- A plan has one `when` value per execution. Conditions indexed over some of the axes are gone, along with the ordinal arithmetic they needed.

| Before | After |
|---|---|
| `MatchingCollectionAxis` | `MappingAxis` |
| `MatchingCollectionBinding` with `axis_indices` + `axis_path_slices` | `InputBinding` with `levels: tuple[AxisLevels, ...]` |
| `MatchingCollectionCondition`, `conditions`, `set_when_values(by_outer_element=)` | `when_values`, `with_when_values`, `when_values_from(outer)` |
| `with_inherited_mapping` | `nested_in` |
| `without_bindings()` | `MatchingCollections().nested_in(outer)` |
| `from_axes(axes, bindings, conditions)` | `MappingPlan(axes, bindings, when_values)` |
| `_axis_is_covered_by_inherited`, `_axes_have_compatible_shape`, `compatible_prefix_shape` | `BaseTree.refines(other)` |
| `component_path_slice(axis_id)`, `components()`, `AxisComponentSpan` | `component(axis_id)`, `components`, `AxisComponent` |
| `len(collection_type.split(":"))` in many places | `BaseTree.rank` |
| `MatchingCollectionAxisReference.to_dict` / `from_dict` | `AxisReference.model_dump(mode="json")` / `model_validate` |
| `("workflow-map", ...)`, `("axis-prefix", ...)`, `("consumer-residual", ...)`, bare `str`/`int` | `WorkflowMapAxisId`, `AxisPrefixId`, `ConsumerResidualAxisId`, `LiteralAxisId` |

Removed without replacement, because nothing on this branch calls them: `extend_context`, `_axes_have_compatible_or_refined_shape`, `CollectionsToMatch.pop`, `MatchingCollectionBinding.subcollection_type`.

The JSON format did not change. 4,000 generated references, about half of them malformed, gave the same output or rejection from the old and new code.

Four behaviors changed in the code without callers. Each has a test that fails on the old branch:

- An input that follows the outer levels of a shared axis selects the outer element. It selected the innermost one, which has the wrong type for the input.
- A shared axis is compared by its outer levels. The old type check used the inner levels, so a `list` was rejected against a `list:paired`.
- Refining an axis fails if the refinement lost an outer element.
- Inputs already bound to an axis still work after it is refined.

## For the subworkflow_mapping rebase

- Use the name table above. `_axes_have_compatible_or_refined_shape(a, b)` is `a.refines(b) or b.refines(a)`. `CollectionsToMatch.pop` has to come back with its caller.
- `nested_in` and `refine_axis` return plans whose `when_values` are complete, one per execution. A nested step sets its own with `with_when_values`; there is no separate inherited condition to combine.
- `nested_in` replaces `when_values_from` in `plan_map_over`. The latter can go once no step is planned on its own.
- Axes, bindings and identities are frozen. The planner assigns `binding.axis_path_slices` in place today.
- `AxisLevels` needs an explicit `stop`; there is no `None` for "the rest".
- A plan copied from another shares its `collections` and `subcollection_types` dicts. The planner adds inherited inputs to them, so it should copy them first.
- `workflow_map` sources must be sorted when the identity is created, not only when it is stored.
- `linked_structure` stays set after `nested_in`. It was `None` after `with_inherited_mapping`.
- Its cherry-pick `77807fafe07` of the prefix shape check is replaced by `BaseTree.refines`.

## The parent's open question

`collection_matching_typing` asks about a nested subworkflow that takes the same empty pair both mapped and whole. The planner there compares each input's *whole* collection structure, and the levels owned by the enclosing subworkflow are only set aside when that structure is non-empty. For an empty `list:paired` one input looks like `list:paired` and the other like `list`.

With axes this comparison isn't needed. Both inputs follow the first level of the enclosing axis, by identity, and only what is left over is matched between siblings: `paired` for the mapped input, nothing for the whole one. The enclosing axis being empty then just means no executions. That needs the planner to assign identities and bind inherited inputs before matching, which #23676 does. It isn't implemented here.

## An existing bug, not fixed

Running a tool with a linked and an unlinked collection puts outputs under the wrong identifiers. With `cat1` over a linked list a1, a2, a3 and an unlinked list x1, x2, the output at x1/a2 contains a1 and x2. 4 of the 6 outputs are wrong, and nothing reports it. Reproduced through the API on the parent. `build_combos` in `lib/galaxy/util/permutations.py` varies the unlinked input fastest, and the implicit collection varies the linked one fastest. By reading, two unlinked inputs whose order in the tool isn't alphabetical have the same problem.

Confirmed on `release_26.2` `6724495c325` (2026-12-27) with [`probes/test_probe_unlinked.py`](probes/test_probe_unlinked.py): only x1/a1 and x2/a3 are right.

The two `when` bugs that commits 1 and 2 fix are on `release_26.2` too: the three new framework workflows fail there, two with wrong outputs or skips and one with `IndexError: list index out of range`.

## Checks

Parent results are for `1fcd0d181c0`.

| Check | Parent | This branch |
|---|---|---|
| Unit: dataset collections, collection semantics, workflows, map-over, tool execution, meta expansion, tool actions | 600 passed, 2 skipped (without collection semantics) | 718 passed, 2 skipped |
| API `test_workflows.py`: map-over, `when`, subworkflow, invocation reports | 110 passed | 110 passed |
| API `test_tools.py`, `test_tool_execute.py`: map-over, matching, unlinked inputs | 117 passed | 117 passed |
| Framework workflows: subworkflow, map, conditional, when | 21 passed | 24 passed |
| mypy, whole project | 33 errors | the same 33 |
| ruff, flake8, black, isort on changed files | not run | clean |

The API, framework and full unit runs were on `57df59eee86`. The pushed head differs from it by one sentence in the collection semantics document; the collection, semantics and map-over unit tests (253) ran again there. Those tests also pass on each commit.

New framework workflows, all failing on the parent and passing here: `subworkflow_conditional_map_over_nested_list`, `subworkflow_map_over_shorter_than_inner_list`, `subworkflow_map_over_with_skipped_inner_subworkflow`.

Not run: the rest of the API and framework suites, integration, Selenium and client tests, and fork CI.

## After the handoff

2026-12-27: fork CI's `test_validate_workflow_tests` failed because nested collections in new `-tests.yml` expectations lacked `class: Collection`. Fixed in the commit that added them, so every SHA here is from after that. The first pushed head was `2e1358e62a8`; only those lines differ. Later that day `22dd5af308c` and `108d7acf0da` moved to `subworkflow_mapping`, so the head is `72ef0f663d0`; 575 unit tests pass on it. The format check and the 3 affected framework workflows pass; the other results above are from before it.
