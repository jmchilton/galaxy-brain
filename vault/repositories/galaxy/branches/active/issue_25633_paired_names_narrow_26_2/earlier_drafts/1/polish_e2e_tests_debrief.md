Run via Fable 5.2 (claude-fable-5-2).

# Polish E2E tests debrief

The builder's grid now carries a `data-description`, the grid selectors the width tests use are grouped under a `list_wizard.grid` component scoped to it, and the two new tests capture screenshots; one commit, `3c6951bd1ab`, not pushed.

Scope: the E2E code added or changed by `ee5ddeca065..HEAD` in `lib/galaxy_test/selenium/test_collection_builders.py` and the selectors those commits added to `navigation.yml`. The parent branch's code was not changed.

## What changed

- **DOM decoration.** The div around the builder's `AgGridVue` in `PairedOrUnpairedListCollectionCreator.vue` has `data-description="paired or unpaired list grid"`. The four selectors this branch added were bare ag-grid classes (`.ag-header-cell`, `.ag-center-cols-viewport`) that would match any grid on the page.
- **`navigation.yml`.** `column_header`, `column_resize_handle`, `column_headers` and `columns_viewport` moved from `list_wizard`'s flat selectors into a `list_wizard.grid` component whose `_` is the new `data-description`, each written as `${_} ...`. Tests reach them through `list_wizard.grid._`, the same way `list_wizard.row._(index=0)` is used.
- **Screenshots.** `test_build_paired_list_columns_fit_grid_width` captures `collection_builder_paired_list_narrow_grid` and `collection_builder_paired_list_columns_refitted`. `test_build_paired_list_keeps_dragged_column_width` captures `collection_builder_paired_list_dragged_column_width_kept`. I looked at the Playwright captures: the narrow one shows both names ellipsized beside the Upload panel, and the dragged one shows the columns stopping short of the wider grid.

## Checked, no change needed

- **Raw selectors.** None in the branch's tests; the two `execute_script` calls take their selectors from `navigation.yml`.
- **Sleeps.** None. The assertions that follow the panel closing are wrapped in `retry_assertion_during_transitions`.
- **Shared abstractions.** The width helpers (`_builder_columns_and_grid_width`, `_builder_column_width`) are each used more than once and are already shared within the test class. Nothing else in the E2E tree measures ag-grid columns, so they stay in the test file.
- **`test_build_paired_list_swapped`.** The removed panel-close workaround needs nothing further. It already captured a screenshot.
- **Client refactor.** Not needed, and the branch targets a release branch.

## Not done

- The older `list_wizard.cell`, `cell_input` and `row` selectors are also unscoped. They predate this branch or belong to the parent branch, so they were left alone.

## What ran

All against this worktree's running Galaxy and Vite.

| Check | Result |
| --- | --- |
| Playwright: `test_build_paired_list_swapped`, `columns_fit_grid_width`, `keeps_dragged_column_width` | 3 passed, 4 screenshots written |
| Selenium: the same three | 3 passed, 4 screenshots written |
| vitest: `PairedOrUnpairedListCollectionCreator.test.ts` | 13 passed |
| Prettier (`.vue`, `navigation.yml`), ruff, black | clean |
| ESLint on the `.vue` | 2 warnings, both present before this change |

A first Playwright run failed two tests with `KeyError: '_'`, because child selectors that use `${_}` have to be reached through the component's `_`. The tests were corrected and both backends rerun.

Not run: the rest of `test_collection_builders.py`, which this commit doesn't touch.
