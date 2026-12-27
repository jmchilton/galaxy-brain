# Implementation debrief

Two bug fixes for steps inside a subworkflow that is mapped over a collection.

| Case | On `release_26.2` | Now |
|---|---|---|
| Conditional subworkflow mapped over a `list:list` | `when` values are looked up by outermost list, so the wrong datasets run or are skipped | each dataset follows its own value |
| A step inside maps over a list longer than the one the subworkflow is mapped over | `IndexError`, even without a condition | runs |
| A nested subworkflow is skipped | unrelated steps scheduled after it are skipped too | only the nested subworkflow is skipped |
| `when` values differ, and a step takes a whole inner list or maps over a longer unrelated list | an unrelated value, or `IndexError` | the workflow fails with a message naming the `when` values |

The last row can make a workflow fail that completed with wrong results. #23676 is what gives those cases a meaning.

## The port

`release_26.2` doesn't have the typing of `collection_matching_typing`, so this isn't a cherry-pick. Method names, docstrings and tests are the same as on `mapping_axes_model`. Annotations in `modules.py` and `type_description.py` are the ones the typing branch adds. `test_map_over.py` is new here and includes that branch's two empty map-over tests, which pass on this code.

## Checks

- The three new framework workflows fail on `release_26.2` and pass here, with 6 other selected framework workflows.
- API `test_workflows.py`, subworkflow, conditional, map-over and collection tests: 143 passed.
- Unit, workflows, dataset collections and tool execution: 516 passed, 2 skipped.
- mypy on the changed modules: no errors in them; ruff, black and isort clean.
- Run with a virtualenv borrowed from another worktree, slightly older than this base's pins.

Not run: the rest of the API and framework suites, integration and Selenium. No independent review yet.
