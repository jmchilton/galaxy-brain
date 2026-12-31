Run via Claude Fable 5.2 at default effort.

The branch now starts with four commits that leave behavior as it is on the base: two of baseline tests, the move of the element identifier builders to a module, and a simplification of that module. The fix and the wider flex change follow. No other part of the implementation could be applied to the base first.

## History

| Commit | What it is |
| --- | --- |
| `656786e3c15` Baseline tests for the paired list builder's dataset cell | Unchanged, still first. |
| `cd9ec190da1` Move the paired list builder's element identifier builders to a module | Unchanged. A pure move. |
| `b99d58784ac` Baseline tests for the paired list builder's element identifiers | New. Pins the moved functions' output. It can't come before the move, since the module doesn't exist until then. |
| `3610d1d1025` Build the paired list builder's element identifiers from shared helpers | New, from the strict review. Same output. |
| `495e1523f02` Show a pair's dataset names in a narrow paired list builder | The fix. Content unchanged. |
| `3e5393e823e` Flex the columns of the sample sheet, collection sheet and data landing grids | Now includes `65f8b4196f3`, which reworked the E2E helper this commit adds, and the strict review's helper and icon-column changes. |
| `f8cc6419c18` Test that the workflow run form's sample sheet columns follow the grid's width | One line changed for the helper's new name. |

The first four can go up as their own pull request.

## What was considered and left in the fix

- **Removing the redraw chain** (`redraw`, `redrawCreator`, the watcher in `FormDataWorkflowRunTabs.vue`). On the base the grid fits once, and that chain is what refits it in the workflow run form. It can only go once the columns flex.
- **`useAgGrid` no longer fitting by default.** A behavior change for every grid, not a refactor.
- **`close_toolbox` and the AG Grid width helpers.** New test infrastructure with no caller on the base. The width assertion fails on the base by design.
- **The CSS move of the ellipsis from the container to each line.** It is the fix.

## Checks

The tree after the restructure is identical to the tree the tests ran on (see [thermo_nuclear_review.md](thermo_nuclear_review.md)). `b99d58784ac`'s tests were run against the moved code before the simplification: 5 passed. `git merge-tree` against `origin/dev` and `origin/release_26.2` reports no conflicts.
