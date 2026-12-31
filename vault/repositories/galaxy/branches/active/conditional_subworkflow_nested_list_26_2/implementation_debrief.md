# Implementation debrief

The part of `conditional_subworkflow_map_over_26_2` that fixes [#25644](https://github.com/galaxyproject/galaxy/issues/25644), on its own.

| Case | On `release_26.2` | Now |
|---|---|---|
| Conditional subworkflow mapped over a `list:list`, a step inside runs per dataset | value looked up by outermost list, so the wrong datasets run or are skipped | each dataset follows its own value |
| A step inside takes whole inner lists, or maps over an unrelated flat list | value by position in the outermost list | unchanged |
| A step inside maps over an unrelated nested list | value by position in the outermost list | value of the dataset at the same position if every position exists, otherwise unchanged |
| A step inside maps over a list longer than the outer one | `IndexError` | unchanged |
| A nested subworkflow is skipped | later steps are skipped too | unchanged |

## How

- An execution's coordinate, such as `(1, 0)`, starts with the coordinate of the subworkflow execution it belongs to. `MatchingCollections.when_values_from` uses that to look up the value.
- The values move from `Tree` to `MatchingCollections`, one per execution in the order `walk_collections` visits them. `Tree.walk_collections` yields elements only.
- When no subworkflow execution corresponds to the step's, `when_values_from` keeps the old lookup by outermost position. No workflow newly fails.

`lib/galaxy`: 75 lines added, 39 removed, in 5 files.

## Commits

1. Baseline: 8 unit tests that also pass on `release_26.2`. Some record a lookup by position that isn't endorsed.
2. The fix, with a framework workflow and a unit test that fail on `release_26.2`.

## Checks

- API and framework workflow tests on conditionals, map-over and subworkflows: 99 passed on `ea864a6dbc3`. The later change to `walk_collections` (see the performance debrief) was rerun with the framework workflows and with the unit tests for dataset collections and map-over (175 passed); fork CI runs the rest.
- Unit, workflows and dataset collections: 567 passed, 2 skipped, before the `walk_collections` change.
- mypy: nothing new compared with the base. ruff, black and isort clean.
- Run with a virtualenv borrowed from another worktree.
