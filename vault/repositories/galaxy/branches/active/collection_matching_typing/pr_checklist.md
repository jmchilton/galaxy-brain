Run via Claude Opus at high effort.

## General

- [ ] What does the user see when it fails? Better for an empty list linked first ("Cannot match collection types." plus the step id), worse for some subworkflows mapped over an empty collection, which schedule on `dev` and now fail, some with a detail-less `unexpected_failure`. Keeping that is John's open call.
  <details>

  **Better**

  - **Empty list linked first** (`9466bd8d462`, `matching.py`). The step fails with `unexpected_failure`, details "Cannot match collection types." and `workflow_step_id`. On `dev`, slicing hit a `KeyError` and the invocation got a bare `unexpected_failure`. Pinned in both orders by `test_empty_list_linked_with_nonempty_list_fails_to_match`.
  - **DCE `default_identifier_source`** (`79c65fb6d28`). Outputs take the declared source's identifiers instead of silently wrong ones. No error before or after. A source whose shape doesn't match the mapping still falls back silently, as on `dev`.

  **Worse: subworkflow mapped over an empty collection** (`9466bd8d462`, `map_over.py`). The four `progress.subworkflow_structure` checks send the empty case down the non-empty path, which already has bugs on `dev`.

  | Subworkflow mapped over an empty... | `dev` | Branch | Non-empty version, `dev` and branch |
  | --- | --- | --- | --- |
  | `list:list:paired`, inner tool takes `paired` | schedules | bare `unexpected_failure` | same bare failure |
  | `list:list`, inner tool takes `paired_or_unpaired` | schedules | bare `unexpected_failure` | same bare failure |
  | `list`, and a second, unmapped `list` feeds an inner `multiple="true"` data input | zero slices | alone in its step: one slice per element of the second list; beside a mapped input: "Cannot match collection types." | also maps over the second list |
  | `list`, and a second, unmapped `list:list` feeds a nested subworkflow's `list:list` input | zero slices | the same two outcomes | also maps over the second list |

  - All rows but the last were run through the API with temporary probes ([`probes/`](probes/)). In row 3, a second list of 3 gave 0 jobs on `dev` and 3 on the branch. The failure in rows 1 and 2 is `assert collection_type == outer_type` in `_consume_outer_structure`, which the branch doesn't touch.
  - Row 4 comes from calling `MapOverPlanner.plan_map_over` with real collection models and a stub progress object, on `dev`'s and the branch's `lib`.

  **Two empty collections of different shape linked together** (`matching.py`). An empty `list` with an empty `list:list` or `list:paired` matched with zero slices on `dev`, and now raises "Cannot match collection types.", as the non-empty versions do. Checked through the tool API with `identifier_source`: 200 on `dev`, 400 on the branch.

  **Programming errors only.** Unenumerated trees raise `NotImplementedError("Cannot ... of a collection whose children are not known")`, and there are new asserts in `matching.py` and `structure.py`. No producer was found for either; one would surface as a bare `unexpected_failure` or a 500.

  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [ ] Are unit tests not just testing the literal implementation? Mostly, but `test/unit/workflows/test_map_over.py` only asserts what two private helpers return for an empty structure, and those values cause regressions above. John accepted this gap (2026-11-24) on the belief that the checks had no visible effect.
  <details>

  - **`test_map_over.py`.**
    - `_reserve_outer_structure(...) == ["list"]` is the reservation that trips the `_consume_outer_structure` assert for an empty `list:list:paired`.
    - `_declared_collection_input_types(...) == ["list:list"]`, for an input declaring `paired`, is the substitution behind the nested-subworkflow row.
    - Both go through a `cast(WorkflowProgress, Bunch(...))`.
  - **Behavior tests are possible.** The earlier checklist said none could tell the old and new checks apart, because zero jobs run either way. The table above shows cases that do.
  - **No test covers** the two plan-loop checks (direct-match skip, `elif is_data_param`) or the nameless-step-input skip in `_add_when_expression_collections`.
  - **The framework guard** `subworkflow_map_over_empty_list.gxwf.yml` passes a one-level list to an inner `cat`, whose plain data input takes the early `continue`. It reaches none of the four checks.
  - **The rest test behavior.**
    - `test_matching.py`: both empty/non-empty orders through `for_collections`, and the structure of empty and unenumerated matches.
    - `test_execution.py`: element identifiers from an HDCA and a DCE source, through the private `_structure_for_output`.
    - `test_structure.py`: the `NotImplementedError` contract.
    - Two API tests: `test_empty_list_linked_with_nonempty_list_fails_to_match` and `test_default_identifier_source_map_over_dce`.

  </details>
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, `0532fa6beb4` adds only tests. One exception: the non-empty-first case of the parametrized empty-list API test passes on `dev` but sits beside its red twin in `9466bd8d462`.
  <details>

  - `0532fa6beb4` changes no Python under `lib/`, only the two `subworkflow_map_over_empty_list` framework files and unit tests.
  - `9466bd8d462`, `79c65fb6d28` and `8dc709b274a` carry the tests for what they change. `cb69edc0b9d`'s test edits (`CollectionTypeDescriptionFactory(None)` to `()`) add no assertions.
  - Rechecked for `test_matching.py` on the new base's `lib`: the baseline version passes (23 passed), and the head version fails only `test_empty_list_first_does_not_match_non_empty_list`. The other red-on-parent runs were done on the pre-rebase commits (`earlier_drafts/3/pr_checklist.md`).
  - After the rebase: 567 unit tests passed, 2 skipped; 43 API tests passed, including both of the branch's own; 5 framework workflows passed, including the guard. Full `make mypy`: no errors in 2,759 files.

  </details>
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A

## Workflow-related

- [x] Which existing workflows change behavior (if any)? Steps linking an empty collection with one of another shape fail cleanly, DCE-sourced `default_identifier_source` outputs get the right identifiers, and some subworkflows mapped over an empty collection go from scheduling to failing or running extra jobs.
  <details>

  - **Empty collection linked with another.** For example, `paste1` whose `input1` comes from `__FILTER_EMPTY_DATASETS__` with every element filtered out. Against a non-empty list it already failed on `dev`, less clearly. Against an empty collection of another shape it scheduled on `dev` and now fails.
  - **DCE identifier source.** Visible only when `default_identifier_source` names a linked input other than the first by name. The only tool in the repository that uses it is `test/functional/tools/identifier_source.xml`.
  - **Subworkflow mapped over an empty collection.** The four rows in the first item. The likeliest is a subworkflow mapped over a list that was filtered to nothing, with a second list shared by every iteration.
    - Restoring `dev`'s `map_over.py` on the branch and keeping the `matching.py` fix brought all four rows back to zero slices in the planner probe, and rows 1 to 3 back to `dev`'s results through the API.
  - **Nameless `WorkflowStepInput`.** Only legacy rows with a null `name`; now skipped, where `sorted()` could raise a `TypeError`.
  - **No change:** the removed inner `when_value is not False` in `ToolModule.execute` (its enclosing `if` guarantees it), and the rebase's `value: StepInputReplacement` annotation in `SubWorkflowModule.execute`.

  </details>
- [x] Who hits this in practice and what is the evidence? Mostly Galaxy developers, as four modules leave the mypy red list. The two fixes and the empty map-over failures rest on tests and probes, with no user report linked.
  <details>

  - `mypy.ini` drops `matching` and `structure` (`8dc709b274a`), then `registry` and `type_description` (`cb69edc0b9d`).
  - Both fixes have API tests, so both bugs are reachable. How often workflows hit them, or the empty map-over cases, is unknown.
  - The tool API accepts `src: "dce"` as a batch value. Whether the tool form ever sends one as a map-over is unconfirmed.

  </details>
- [x] Were simpler or existing approaches considered? If yes, describe which and why they weren't pursued. If no, why not? Yes, in `scope_evaluation.md`, and both fixes reuse existing idioms (`is None`, `get_collection`). Leaving `map_over.py` as it is on `dev` was passed over on a wrong premise and is worth another look.
  <details>

  - **`map_over.py`.** The scope evaluation recommended the `is None` checks for consistency, after tracing "no divergence". The probes found divergence for each of the four checks. Options for John: keep `dev`'s truthiness checks here, keep `is None` and accept the failures, or keep it and fix the non-empty bugs too.
  - **Also weighed:** several PR splits, and keeping `MatchingCollections.structure` optional, which would bring back three asserts in `execute.py`.
  - **Left to #23676:** passing `when_values` into the walk, dropping `is_leaf`/`children_known`, caching `structure`.
  - **Tried and dropped:** `isinstance` in `CollectionTypeDescription.compatible()`, because it breaks duck-typed callers. It uses a `cast`.

  </details>
