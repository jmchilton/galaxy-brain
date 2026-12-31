Run via claude-opus-5-6 at high effort.

# Test challenges

Only test files changed. The commits are now `0f5523c0e3c` (baseline tests) and `825ebc08836` (the fix).

## Dropped

- `test_walking_a_nested_structure`, and the `__getitem__` it needed on `MockCollection`. It tested the new `Tree` methods directly, and without the fix it failed only because they don't exist.
- `test_when_values_of_nested_list_follow_its_elements`. The framework workflow tests the same case.
- The two tests of an empty map-over that set no `when` values. They checked how a step's map-over is planned, which this branch doesn't change. `conditional_subworkflow_map_over_26_2` still has them.

## Rewritten

- `test_map_over.py` faked the app, the collection manager and the workflow progress with `Bunch` and a lambda. It now uses the real `WorkflowProgress` and `DatasetCollectionManager`, and the shared `MockTrans`.
- The empty-inner-list test is now part of `test_when_value_covers_every_deeper_element`.
- The framework workflow only checked that a skipped file's output didn't contain `false`. It now checks that the output is a skipped placeholder (`expression.json`) and that a copied file is `txt`.

## Added

- `test_when_value_of_nested_dataset_covers_every_deeper_element`: the subworkflow is mapped over a `list:list`, and a step inside maps over a `list:list:list`, as after a tool that splits each file. It fails without the fix.
- Baseline: a single `when` value applies to every element of another, longer list.
- Baseline: the lookup by outermost position, for a step that takes whole inner lists and for an unrelated nested list. No unit test reached that code before.

## Kept

- The unit tests stay unit tests. They cover variations of one lookup, and a workflow run for each would be much slower.
- Three baseline tests record behavior that is probably wrong. A comment says so. They show that the fix leaves those cases alone.
- No Selenium test: nothing in the interface changes.

## Results

- Without the fix, the 7 baseline tests pass. The new unit test fails on its values, and the framework workflow fails because a file that should be skipped was copied.
- With the fix, all 8 unit tests and the framework workflow pass.
- I broke `when_values_from` in nine ways, one at a time. Each time at least one unit test failed.
- Unit tests for workflows and dataset collections: 567 passed, 2 skipped.
- ruff, black, isort and flake8 are clean. mypy reports the same 3 errors as the base.

## Suggested changes outside the tests

- The fix commit message and the implementation debrief say that a step mapping over an unrelated collection behaves as before. That isn't always so. If the unrelated list is also nested and each of its positions exists in the subworkflow's list, its values are now matched position by position. With a subworkflow over lists of 2 and 2 (values true, false, false, true) and a step over an unrelated nested list of 2 and 1, the step's values were true, true, false and are now true, false, false. The new result is easier to defend, but the text should say it changed.
- `when_values_from` walks `structure` and `slice_collections` walks `linked_structure`. They are the same for workflow steps, which never add unlinked collections. Using `linked_structure` in both would make that plain.
