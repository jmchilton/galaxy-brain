# Baseline refactor

Run via Opus 5.6 at high effort.

Two refactorings now come before the fix: `tab_to` moves to the shared Selenium mixin, and the wizard cards move to a new `SelectableCard` that behaves as before.

| # | Commit | Kind |
|---|---|---|
| 1 | `828431e3991` Baseline tests for picking wizard cards and dialog items | Tests, unchanged |
| 2 | `a6a3ab4cace` Move tab_to into the shared Selenium mixin | Refactor |
| 3 | `8ec32719f8d` Extract SelectableCard from the wizard cards | Refactor |
| 4 | `821df0841ed` Let keyboard users pick the import, sample sheet and export wizard cards | Fix |
| 5 | `840dd8ea89f` Let keyboard users pick an item in the selection dialogs | Fix |
| 6 | `d093de21f53` E2E tests for picking wizard cards and a collection by keyboard | Tests |

- **`tab_to`** was part of the E2E commit. It is now the same commit as on `issue_25631_keyboard_notebook_cell_26_2`, cherry-picked. It isn't a pure move: the method also learns to match visible text and exact names.
- **`SelectableCard`** first holds only the title, borders, header and click handler that the cards had in common. A click on a link still picks the card, and `CollectionTypeCards` and `WhichBuilder` keep their own `role`, `tabindex` and key handlers. The fix in commit 4 then changes 3 components instead of 15.
- **`SelectionList.vue`** has no refactoring to split off.

## Checks

- Commit 1, on the base: 73 files, 506 tests passed.
- Commit 3: the same 506 tests passed with no test changed, and `vue-tsc` is clean.
- Final commit: 511 tests passed. Its files differ from the previous tip `0e1c9a166f8` only in `SelectableCard.vue`, from the [thermo-nuclear review](thermo_nuclear_review.md).
- Commit 2 has no run of its own. The browser tests need to run on the final commit.
