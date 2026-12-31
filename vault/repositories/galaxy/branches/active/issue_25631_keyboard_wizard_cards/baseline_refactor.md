# Baseline refactor

Run via Opus 5.6 at high effort.

A third refactoring now comes before the fixes, and the commit that expanded the scope is split up, so the selection dialogs use the table's button from the start.

| # | Commit | Kind |
|---|---|---|
| 1 | `828431e3991` Baseline tests for picking wizard cards and dialog items | Tests, unchanged |
| 2 | `a6a3ab4cace` Move tab_to into the shared Selenium mixin | Refactor, unchanged |
| 3 | `8ec32719f8d` Extract SelectableCard from the wizard cards | Refactor, unchanged |
| 4 | `24455932b26` Make room for a row button in the clickable tables | Refactor, new |
| 5 | `46da52b9006` Let keyboard users pick the import, sample sheet and export wizard cards | Fix |
| 6 | `fed20d368ac` Let a clickable table give its rows a button | Fix, in `galaxy-ui` only |
| 7 | `32a7c8d4195` Let keyboard users pick an item in the selection dialogs | Fix |
| 8 | `540a82cd1d1` Let keyboard users open the rows of the other clickable tables | Fix |
| 9 | `2062fc2b92c` E2E tests for wizard cards, dialogs and tables by keyboard | Tests |

- **Commit 4** has three parts:
  - The link to a workflow step's job gets its own column. This is a small visible change.
  - `ResolutionIndex` lists its columns directly.
  - `GTable`'s helper for options set per row gets a general name.
- **Commit 7** replaces the one that built a button by hand in `SelectionList`, which the next commit then removed.
- **Commits 6 to 8** were one commit with 15 files. Now the shared component comes first, then its users.

## Checks

- **Commit 4:** the unit tests of the areas it touches pass without changing any test, and `vue-tsc` is clean. The run used a temporary copy of the client, with the 7 failures that the [test debrief](test_challenges_debrief.md) explains.
- **Commit 9:** the full client suite passes and `vue-tsc` is clean. Compared with the previous tip `6a252f3946a`, only the edits from this round differ.
- **Commits 5 to 8** have no test run of their own.
