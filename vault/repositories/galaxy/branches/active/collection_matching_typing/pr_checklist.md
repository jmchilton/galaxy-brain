Run via Claude Opus at high effort.

## General

- [x] What does the user see when it fails? "Cannot match collection types." with the step id in a workflow, or as a 400 from the tool API, where `dev` gave no details or ran with an order-dependent output type.
  <details>

  - **Empty list linked first** (`7aa593ce879`): the invocation fails with that message and the step id, instead of a bare `unexpected_failure` from a `KeyError`.
  - **Empty collections of different structure** (`7aa593ce879`): refused with that message. John decided this is a bug fix.
  - **DCE `default_identifier_source`** (`9184c20a7b8`): no error before or after; the identifiers are now the declared ones.
  - **Typing** (`252bdbde148`): no outcome changed in 24,720 generated matching and planning cases run on `dev`'s and this commit's `lib`, counting any exception other than a `MessageException` as one outcome.
  - **Still without details, as on `dev`:** operations on an unenumerated tree. A subworkflow mapped over `list:list:paired` that shares an unmapped `list:list` with a tool's `list` input can reach one.

  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, they assert matches, slices, output identifiers and the exception contract.
  <details>

  - `test_matching.py` goes through `for_collections`: an empty list with other structures in both orders, and two empty lists.
  - `test_map_over.py` calls `plan_map_over` and asserts zero slices for an empty subworkflow map-over. Both tests fail if the planner's checks become `is None`.
  - `test_execution.py` calls the private `_structure_for_output`, but asserts the output's element identifiers. An API test covers the same bug end to end.
  - `test_structure.py` pins that a tree of another type doesn't match an unenumerated one, and `NotImplementedError` for the rest.
  - Gap: nothing covers the nested subworkflow case under "Which existing workflows change behavior".

  </details>
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, `552171d383d` adds only tests, and they pass on `dev`'s code.
  <details>

  - On `552171d383d`, whose `lib/galaxy` is `dev`'s: 44 passed in the four affected unit files, and the three empty map-over framework workflows pass.
  - Each fix's unit tests fail without it. The head's tests on the typing commit's `lib` give 6 failures: five empty-list cases and the DCE one. On `7aa593ce879` only the DCE one fails. On the head all 53 pass.
  - `7aa593ce879` also holds a few cases that pass on `dev`, such as two empty lists, because it is the same patch as the `release_26.2` fix.

  On `1fcd0d181c0`: 573 unit tests passed and 2 were skipped, 46 API tests and 26 framework workflows passed, and full mypy reported no errors in 2,759 files. An earlier framework run hung after 20 passes when the machine's `/tmp` quota ran out during an upload; the rerun was clean.

  </details>
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A

## Workflow-related

- [ ] Which existing workflows change behavior (if any)? Steps linking empty collections of different structure now fail to match, including some nested subworkflows in an empty map-over that complete on `dev`; DCE-sourced identifiers are corrected.
  <details>

  **Fails here, though `dev` completes it: a nested subworkflow inside an empty map-over** (`7aa593ce879`)

  - Example: a subworkflow with a `paired` input, mapped over a `list:paired`. A nested subworkflow uses each pair twice: a dataset input maps over it, and a `paired` input takes it whole.
  - Through the API ([probe](probes/test_probe_nested_mixed.py)): with elements it completes and runs its jobs on `dev` and on the branch. With an empty `list:paired`, `dev` completes with no jobs and the branch fails with "Cannot match collection types."
  - A second shape, over a `list` with a made `list` and a made `paired`, fails the same way when empty. It isn't a regression for real use: with elements the nested invocation already fails on `dev`.
  - Cause: for an input with only `collection_type`, `_declared_collection_input_types` falls back to the outer structure's type, but an empty structure is falsy. The empty run therefore plans the whole-collection input as mapped and gives the two inputs different structures. `dev` hid that by replacing the first empty structure.
  - Found by comparing empty and non-empty plans for 9,625 well-typed two-input steps on `dev`'s and the head's `lib`. It happened in 266, all with a nested subworkflow's collection input and none with only tool inputs. In some of them an inner tool fails later on `dev` when there are elements.
  - `empty_collection_matching_26_2` carries the same patch and fails the same probe; its base on `release_26.2` passes.

  **Other changes**

  - **Scheduled on `dev`, fails here:** linking empty collections of different structure, such as `list` with `list:paired`, or nested lists with different numbers of empty lists.
  - **Still schedules, may differ:** two empty collections of compatible types (`list:paired` with `list:paired_or_unpaired`) take the first input's type for the output, not the last's.
  - **Fails either way:** an empty list linked with a non-empty one. Only the message changes.
  - **DCE identifier source:** only when `default_identifier_source` names a linked input other than the first by name.
  - **`map_over.py`:** keeps `dev`'s four truthiness checks and only skips a step input with a null name.

  </details>
- [x] Who hits this in practice and what is the evidence? Mostly Galaxy developers, as four modules leave the mypy red list; the two bugs are reproduced by API tests, with no user report linked.
  <details>

  - **Empty list:** likeliest after a filter step removes every element and its output is linked with another list.
  - **DCE source:** needs a tool declaring `default_identifier_source`. The only one in the repository is the test tool `identifier_source.xml`. The tool API accepts a batch `src: "dce"`; whether the tool form sends one is unconfirmed.
  - **Nested subworkflow case:** found by enumeration. No workflow that does this is known.

  </details>
- [x] Were simpler or existing approaches considered? If yes, describe which and why they weren't pursued. If no, why not? Yes: typing alone would have left two bugs in lines it rewrites, and `is None` in the planner broke empty map-overs, so only `matching.py` uses it.
  <details>

  - **Typing only:** rejected in `scope_evaluation.md`, because both bugs sit in code the typing already edits.
  - **`is None` in `map_over.py` too:** tried and undone. It sends empty map-overs down the non-empty path, where some fail or run jobs.
  - **Optional `MatchingCollections.structure`:** would bring back three asserts in `tools/execute.py` for a case `for_collections` never builds.
  - **Left to #23676, which redesigns them:** passing `when_values` into the walk, dropping `is_leaf`/`children_known`, caching `structure`.

  </details>
