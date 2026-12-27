Refactor ahead of 🔀 #23676 - bringing subworkflow mapping in line between the workflow editor and the backend.

| Case | `dev` | This PR |
| --- | --- | --- |
| Workflow step mapping two linked inputs, the first (by input name) an empty list and the other not | ❌ invocation fails with a bare `unexpected_failure`: no details, no step (a `KeyError` inside slicing) | ✅ fails with "Cannot match collection types." and the step id, as it already does with the inputs the other way round (both orders now pinned by an API test) |
| Tool linking an empty `list` with an empty `list:paired` | ❌ runs, with an output type that depends on input order | ✅ 400 "Cannot match collection types.", as with non-empty collections |
| Subworkflow mapped over an empty collection, holding a nested subworkflow that takes one collection whole and maps a dataset input over one of another shape (e.g. over an empty `list:paired`, using each pair both ways) | ✅ completes, runs no jobs | ❌ invocation fails with "Cannot match collection types."; this example works with elements |
| Tool mapped over a `src: "dce"` input named by an output's `default_identifier_source`, which sorts after another linked input | ❌ output silently takes the first linked input's element identifiers | ✅ output takes the named input's identifiers |
| `mypy.ini` red list | `matching`, `structure`, `registry` unchecked; `type_description` partly typed | ✅ all four fully typed, off the red list |

The collection matching and structure modules decide how every mapped-over tool and workflow step is sliced into jobs, and #23676 rewrites them. They were untyped and on the mypy red list, so a `Tree`, an unenumerated `UninitializedTree`, `None` and the shared `leaf` singleton were all interchangeable as far as the checker knew. ***Typing them turned up two places that test a tree's truthiness or read the wrong collection, and both are user-visible bugs, so this isn't a behavior-neutral typing PR:*** each fix is its own commit with unit and API tests that fail without it.

- **Empty list linked first.** `MatchingCollections.__attempt_add_to_linked_match` used `if not self.linked_structure:`. An empty list's `Tree` is falsy, so a later linked input silently replaced it and slicing then hit a `KeyError`. It now checks `is None`. ***Linking an empty list with a non-empty one still fails, as it should; the invocation now says why.*** Direct tool and API runs that link an empty list with a non-empty one are unaffected: they already reject mismatched lengths before matching. `collection_semantics` now states the rule for empty collections.
- **DCE identifier source.** `ExecutionTracker._structure_for_output` read `source_collection.collection`, which for a `DatasetCollectionElement` is its *parent* collection, so the shape check failed and the output fell back to the first linked input's identifiers. It now goes through `get_collection`, as `sliced_input_collection_structure` above it already does. Few tools declare `default_identifier_source` (in this repository only a test tool), and it needs a `src: "dce"` batch, so this mostly matters to API users.

***Beyond those two fixes, it changes how mapping is typed, not how it's computed: the axes model and the rest of #23676 stay there, and #23676 will be rebased onto this in place of its own interleaved typing commits.***

***`workflow/map_over.py` has four similar truthiness checks on the enclosing subworkflow's structure, and they stay as they are on purpose.*** There, treating an empty map-over like a non-empty one makes invocations fail or run jobs where `dev` correctly runs none, so new unit and framework tests pin that instead.

<details><summary>What the typing changes</summary>

- `BaseTree` is an abstract base for `Tree` and `UninitializedTree`. Operations that need enumerated children (`__len__`, `walk_collections`, `compatible_shape`) raise `NotImplementedError("... children are not known")` on an `UninitializedTree`, where they raised a bare `Exception` or an `AttributeError`. So does `Tree.compatible_shape` given an `UninitializedTree` of a compatible type; one of another type still doesn't match.
- `walk_collections` builds each element dict directly, dropping two loop closures and the `dict_map` helper; `compatible_shape` is three flat `isinstance` checks.
- `Structure = Leaf | BaseTree`, plus `WhenValues`, `CollectionSlice` and `CollectionTypeLike` (`str | CollectionTypeDescription`, the two forms tool inputs and workflow planning pass for a subcollection type) as named aliases.
- `CollectionsToMatch` holds `CollectionToMatch` dataclasses instead of `Bunch`es.
- `MatchingCollections.structure` returns `BaseTree`, not `None`: `for_collections` returns `None` when nothing is mapped, so a match always has a tree. It no longer stamps `when_values` on the shared `leaf` singleton.
- `type_description.py` and `registry.py` are fully annotated; the `hasattr(..., "collection_type")` duck typing behaves as before.
- Dead code removed: `Leaf.sliced_collection_type` (it returned the builtin `input`) and a no-op branch in `tool_output_to_structure`.
- `workflow/modules.py` narrows values it dereferenced unchecked, and drops an inner `if when_value is not False:` in `ToolModule.execute` that its enclosing `if step.when_expression and when_value is not False:` already guarantees. `tools/execute.py` calls `Tree.for_dataset_collection` on the class rather than through an instance.
- The map-over planner skips a step input with no name rather than using `None` as a connection key; `WorkflowStepInput.name` is nullable, and current code always sets it.

</details>

## Risks

One workflow shape gets worse: some nested subworkflows inside a subworkflow mapped over an empty collection now fail where `dev` completes without running jobs. Otherwise risks are minimal - this change doesn't lock Galaxy into particular difficult to change choices (a two-way door). The other user-visible changes are a clearer error for an invocation that already failed, a refusal to link empty collections of different structure, and correct identifiers where they were silently wrong.

<details><summary>Risk Details</summary>

- The nested subworkflow case is caused by the `is None` check. For an empty map-over the planner treats the whole-collection input as mapped too, giving the two inputs different structures; `dev` hid that by replacing the first empty structure. The `list:paired` example is confirmed through the API, empty and with elements, on `dev` and here. No test in this PR covers it, and no existing workflow is known to do it. The 26.2 branch under Context has the same check and fails the same way.
- Outputs of a tool mapped over a `src: "dce"` input named by `default_identifier_source` now get different element identifiers, the ones the tool declares.
- A tool or workflow step that links two empty collections of different structure (e.g. `list` with `list:paired`) could run and now fails to match. Two of compatible types still match, and the output takes the first input's type rather than the last's.
- The empty-list-first workflow failure is still an `unexpected_failure`, now with details and a step id.
- Operations on an unenumerated tree raise `NotImplementedError` instead of `Exception`/`AttributeError`; no `except` site catches either.
- New asserts encode invariants (a match has a structure; slicing has a linked structure; a DCE being walked has a child collection). Traces found no path that breaks them; if one does, it fails as bare as before.
- Not fixed: a `default_identifier_source` collection that is itself mapped over a subcollection type (e.g. `list:paired` over `paired`) still fails the shape check and falls back silently, as on `dev`.

</details>

<details><summary>Risk Review Advice</summary>

The two fixes are small and separately committed: `7aa593ce879` (`is None`) and `9184c20a7b8` (`get_collection`). The commit worth reading slowly is the typing commit `252bdbde148`, in particular `MatchingCollections.structure` and `walk_collections`/`compatible_shape` in `structure.py`, which were restructured rather than just annotated.

History: baseline tests that pass on `dev` (`552171d383d`, including three framework workflows that map a subworkflow over an empty collection), a type-description prep commit (`9171b2292a1`), dead-code removal (`64f22bad653`), the typing (`252bdbde148`), the two fixes, then typing `type_description.py` and `registry.py` (`1fcd0d181c0`).

</details>

## Context

Part of 🔀 #23676, used to type the matching and structure code its axes model rewrites; extracted so it can be reviewed on its own. The empty-list fix is also on [🌿empty_collection_matching_26_2](https://github.com/jmchilton/galaxy/tree/empty_collection_matching_26_2) for `release_26.2`. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>Modest expansion, taken: both latent bugs fixed and two neighbor modules typed.</summary>

The first pass covered only `matching` and `structure`. The evaluation reproduced both bugs with real model objects and recommended fixing them in the code the branch already rewrites, plus typing `type_description.py` and `registry.py`. Left out because #23676 redesigns them: passing `when_values` into the walk, removing the `is_leaf`/`children_known` flags, caching `structure`. It also recommended `is None` for the planner's four checks; that was tried and undone, because it broke some empty subworkflow map-overs.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/collection_matching_typing/scope_evaluation/). Run via Claude Opus at high effort.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>Baseline tests, a prep commit and dead-code removal lead; the typing follows as one commit.</summary>

Tests that pass on `dev` come first, then the `CollectionTypeLike` alias and return types, then dead-code removal, each standing alone on `dev` with unchanged mypy errors. Review fixups were folded into the typing commit; the tree was unchanged by the reorder.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/collection_matching_typing/baseline_refactor/). Run via Claude Opus at high effort.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>Caught a regression in the first typing pass; tests added for it and for the new exception contract.</summary>

The first pass wrote `self.linked_structure or leaf`, which made mapping over an empty list produce no structure and an unenumerated one raise. It never reached `dev`; the explicit `None` check is back and two baseline tests pin `dev`'s behavior. `test_unenumerated_tree_rejects_element_queries` pins `NotImplementedError`. Nothing reads `when_values` off the leaf, and no `except` site caught the old exception types.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/collection_matching_typing/test_challenges_debrief/). Run via Claude Opus at high effort.

</details>

### ✅ Second Frontier Model Review

<details><summary>Two passes; no findings, then one finding refuted.</summary>

The second pass read the removed inner `if when_value is not False:` in `ToolModule.execute` as making the when-expression evaluation unconditional. It's still inside `if step.when_expression and when_value is not False:` and nothing between the two reassigns `when_value`.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/collection_matching_typing/codex_review/). Run via gpt-6-sol at medium effort.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>Six findings acted on; the rest are behavior changes or #23676's territory.</summary>

`BaseTree` became abstract with one "children not known" helper; `walk_collections` lost two loop closures and `dict_map`; `compatible_shape` is flat `isinstance` checks; `structure` became non-optional, so `tools/execute.py` needs no new `None` asserts; `CollectionTypeLike` replaced repeated unions. Two declined findings (the truthiness check in `matching.py` and the DCE source) were later fixed via the scope evaluation.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/collection_matching_typing/thermo_nuclear_review/). Run via Claude Opus at high effort.

</details>

### ❌ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>8 of 9 items pass; one nested subworkflow shape that ran no jobs on an empty collection now fails.</summary>

- [x] What does the user see when it fails? "Cannot match collection types." with the step id in a workflow, or as a 400 from the tool API, where `dev` gave no details or ran with an order-dependent output type.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, they assert matches, slices, output identifiers and the exception contract.
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, `552171d383d` adds only tests, and they pass on `dev`'s code.
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
- [ ] Which existing workflows change behavior (if any)? Steps linking empty collections of different structure now fail to match, including some nested subworkflows in an empty map-over that complete on `dev`; DCE-sourced identifiers are corrected.
- [x] Who hits this in practice and what is the evidence? Mostly Galaxy developers, as four modules leave the mypy red list; the two bugs are reproduced by API tests, with no user report linked.
- [x] Were simpler or existing approaches considered? If yes, describe which and why they weren't pursued. If no, why not? Yes: typing alone would have left two bugs in lines it rewrites, and `is None` in the planner broke empty map-overs, so only `matching.py` uses it.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/collection_matching_typing/pr_checklist/). Run via Claude Opus at high effort.

</details>

## How to test the changes?

- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).

<details><summary>Tests</summary>

- Unit:
  - `test/unit/data/dataset_collections/test_matching.py`: an empty list against a non-empty list and empty nested collections in both orders, two empty lists, structure of empty and unenumerated collections.
  - `test_structure.py`: `UninitializedTree` element queries raise `NotImplementedError`; a tree of another type isn't compatible with one.
  - `test/unit/app/tools/test_execution.py`: `default_identifier_source` from an HDCA and from a DCE.
  - `test/unit/workflows/test_map_over.py`: in a subworkflow mapped over an empty collection, a nested collection and an unmapped one both plan zero slices.
- API:
  - `test_tools.py::TestToolsApi::test_cannot_link_empty_collections_of_different_types` (both orders) and `test_link_empty_lists`: an empty `list` with an empty `list:paired` gets a 400; two empty lists run no jobs.
  - `test_workflows.py::TestWorkflowsApi::test_empty_list_linked_with_nonempty_list_fails_to_match` (both orders): invocation fails with details "Cannot match collection types." and the step id. Without the fix the empty-first case has no details (`KeyError` in the log).
  - `test_tools.py::TestToolsApi::test_default_identifier_source_map_over_dce`: `outputB` takes the DCE's `[x, y]`. Without the fix it gets `inputA`'s `[p, q]`.
- Framework, each mapping a subworkflow over an empty collection (all pass on `dev`; the last two fail if the planner checks become `is None`):
  - `subworkflow_map_over_empty_list`: the output is an empty `list`.
  - `subworkflow_map_over_empty_list_unmapped_input`: a non-empty list shared by every iteration runs no jobs.
  - `subworkflow_map_over_empty_nested_list`: an empty `list:list` into a `paired_or_unpaired` input is scheduled.
- Typing: `make mypy` reports no errors.

</details>

## License
- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
