Run via Fable 5.2.

# Thermo-nuclear code quality review

A Fable 5.2 subagent reviewed the net diff `ee5ddeca065..771e9534674` and acted on four of its nine findings itself: a file pushed past 1,000 lines, a positional `undefined` in the `useAgGrid` call, a second near-synonym of `resize` in its return value, and a merge conflict with `dev`. It built its largest finding, AG Grid's column `flex` in place of the whole refit mechanism (finding 5), on a side branch and left the decision to me.

I adopted it. Before doing so I checked the screen it had not tried: in the workflow run form the builder's grid fills its width, narrows to the minimum widths when the Upload panel opens, and fills again when it closes, with the forced redraw gone. Back and Next in the wizard rebuild the grid, which the existing E2E tests cover. The refit design is kept as alt `issue_25633_paired_names_narrow_26_2_alt_refit_on_resize` ([alts/refit_on_resize.md](alts/refit_on_resize.md)).

Two of the subagent's commits don't appear in the final history. `24e2ad9ea1f` reshaped the `useAgGrid` options, which the flex design returns to the parent's signature, and `2a33c85777d` is folded into the fix. The builder now passes `useAgGrid` a function that does nothing, since flexed columns need no fit, and that also avoids an import line that conflicted with `dev`.

## Not acted on

- **Forward and reverse lines are two copies of one template block** (finding 6). The copies predate the branch, which added one attribute to each. A `v-for` would build the `data-description` values from a variable, and the E2E selectors could no longer be found by searching for them.
- **`unpairedTitle` repeats the template's "name (extension)" layout** (finding 7). The template styles the name and the extension differently, so one string can't serve both.
- **`_builder_columns_and_grid_width` returns a pair and two of its four callers drop half** (finding 8). Splitting it would read the two widths at different moments while the panel animates.
- **`as object` cast on `importOriginal()` in the creator test** (finding 9). Other tests in the client do the same.

## Details

### What I changed

| Commit | Finding | Change |
| --- | --- | --- |
| `24e2ad9ea1f` | 2, 3 | `useAgGrid` takes one options object, and `refit` is folded into `resize`. |
| `2a33c85777d` | 4 | The paired dataset column's `minWidth` moves below `rowDrag`. |
| `98d64df9cf3` | 1 | The element identifier builders move out of the creator into `pairedOrUnpairedRows.ts`. |

`READABLE_COLUMN_MIN_WIDTH`, its doc comment and the three copied `minWidth` lines are untouched.

### Findings

#### 1. High: the branch pushed `PairedOrUnpairedListCollectionCreator.vue` from 999 to 1,004 lines

Five added lines crossed the threshold. Three of them are the lines copied from the `release_26.0` branch, so they can't move, which rules out extracting the column definitions.

**Fixed.** `flatListIdentifiers`, `pairedListIdentifiers` and `unpairedDataset` only read the rows and the collection type. They moved to `client/src/components/Collections/pairedOrUnpairedRows.ts` with the `RowT`, `StatusType` and `UnpairedDataset` types. The bodies are unchanged except that the rows and the collection type are now arguments. The component is 906 lines.

This commit is unrelated to the bug and stands alone, so it can be dropped if a refactor is unwelcome in a `release_26.2` bug fix. The moved region is identical on `dev`, so the move merges forward cleanly.

#### 2. Medium: `useAgGrid(undefined, { refitOnResize: true })`

The composable had an optional positional argument followed by an options object, so the one caller that wanted the option passed `undefined` first.

**Fixed.** The signature is `useAgGrid({ forceGridSize, refitOnResize }: UseAgGridOptions = {})`. `RuleGrid.vue`, the only caller with its own sizing function, now passes `{ forceGridSize: resize }`. The three callers with no arguments are unchanged. `dev` has the same five callers, so the merge forward needs no follow-up.

#### 3. Medium: `refit`, `resize` and `resizeOnNextTick` returned side by side

`refit` was `resize` with a guard, and with `refitOnResize` off the two were the same function. A caller had to know which one to use.

**Fixed.** `resize` carries the guard: it leaves the columns alone once the user has sized one. Only a grid with `refitOnResize` records that, so the other grids behave as before. The builder's `redraw` is `resize` again, which matches `dev` and keeps the protection the Codex review asked for. `userSizedAColumn` is now declared before the functions that use it.

#### 4. Medium: merging forward to `dev` conflicted

`dev` adds `cellDataType: false` to the paired dataset column directly after `cellRenderer`, which is where this branch put `minWidth: PAIRED_DATASET_CELL_MIN_WIDTH`. `git merge-tree` reported a conflict in the creator.

**Fixed.** The `minWidth` line moved below `rowDrag: true`. `git merge-tree` against `origin/dev` and `origin/release_26.2` now reports no conflicts.

#### 5. High: AG Grid's column `flex` does what the refit logic does

`useAgGrid` gained an option, two event listeners, a flag and a rule about which `columnResized` events count as the user's. All three defects the Codex review found were in that code. AG Grid 31.3.4 already has the behavior:

- A column with `flex` shares the grid's width with the other flex columns and respects its `minWidth`.
- The grid recalculates the shares whenever its viewport's width changes.
- A column the user drags loses its `flex` and keeps its width (`Column.setActualWidth` clears `flex` for any source but `flex` and `gridInitializing`).

**Not applied to the branch; built on `issue_25633_paired_names_narrow_26_2_alt_flex_columns`.** That commit sits on top of this branch's head and does the following:

- The builder's `defaultColDef` takes `flex: 1`; Discard and Status take `flex: 0`.
- The builder sets `gridApi` itself when the grid is ready, because `sizeColumnsToFit` would clear every column's `flex`.
- `useAgGrid.ts` goes back to the parent branch's text plus `READABLE_COLUMN_MIN_WIDTH`, and `RuleGrid.vue` is unchanged from the parent.
- The redraw chain goes: `redraw` on the builder, `redrawCreator` on `CollectionCreatorIndex.vue`, and the watcher in `FormDataWorkflowRunTabs.vue` that is commented as a hack for AG Grid not resizing by itself.

It is 19 lines added and 71 removed against this branch's head.

What differs for the user:

- In a wide grid Discard and Status stay 65px. Today they grow in proportion with the other columns.
- After a drag, the columns that still flex keep following the grid's width. Today all refitting stops.

What I did not check in a browser:

- The workflow run form's Create tab, which is where the removed redraw ran.
- Back and Next in the wizard.

I also ruled out `autoSizeStrategy: { type: "fitGridWidth" }`: it fits once, when the columns are ready, and not again when the grid's width changes.

#### 6. Low: the forward and reverse lines duplicate each other

Not acted on; see above.

#### 7. Low: `unpairedTitle` and the template both compose "name (extension)"

Not acted on; see above.

#### 8. Low: the E2E width helper returns a tuple that callers half-use

Not acted on; see above. The four helpers are otherwise small and each has one job.

#### 9. Low: `as object` cast in the creator test's mock

Not acted on; see above.

### Verification

On the branch head `98d64df9cf3`:

| Check | Result |
| --- | --- |
| vitest: cell, creator, `RuleBuilder` and `Collections/sheet` tests | 127 passed |
| `vue-tsc --noEmit` | clean |
| eslint and prettier on the changed files | no errors; one existing `@gridReady` hyphenation warning in each of the creator and `RuleGrid.vue` |
| Playwright, `-k paired` | 7 passed |
| Playwright, `-k list_of_lists` (covers the moved `flatListIdentifiers`) | 1 passed |
| Selenium, `-k "columns_fit or dragged or swapped"` | 3 passed |
| `git merge-tree` against `origin/dev` and `origin/release_26.2` | no conflicts |

On the alt branch `33c0eab1836`:

| Check | Result |
| --- | --- |
| vitest: cell, creator, `RuleBuilder` and `FormData` tests | 187 passed |
| `vue-tsc --noEmit` | clean |
| Playwright, `-k "columns_fit or dragged"` | 2 passed |
| Selenium, `-k "columns_fit or dragged"` | 2 passed |

The other paired builder tests were not run on the alt branch.
