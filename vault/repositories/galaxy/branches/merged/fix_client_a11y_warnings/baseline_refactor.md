Run via Claude Opus 5.6 at medium effort.

The branch now starts with the baseline tests and three refactoring commits; the 21 fixes follow, one per area, with every fixup squashed in. The final tree is unchanged.

## Baseline tests

`6e74c14cf11` holds the seven new E2E tests and `DataDialogSearch.test.ts`. Its test hooks are applied to the base's markup in `ToolSection.vue`, `ToolPanelLabel.vue`, `ToolBox.vue` and `ContentOptions.vue`.

The selected-items selector looks for the checked icon there, because the base has no `aria-pressed`. The history items commit switches it to `aria-pressed`.

## Refactoring

- `f496c35d39d` Share the remote file browser's columns: one list instead of two copies. The names for the columns without a heading come later, with the table columns fix.
- `ea63c323dfc` Share the visually hidden rule in galaxy-ui: a mixin for the badge, dropdown and tooltip. `GTable` uses it from the table columns fix on.
- `92c059d6621` Share the line diff between the page diff views: `LineDiff` and `LineDiffStats`, still in the old colours. **It changes one behaviour**, and its message says so: two of the three copies left out the last line of a page that doesn't end in a newline. The colours change in the page diffs fix.

## Placed differently from the fixups

- The library description hooks and the rewritten `test_rendered_markup.py` are in "Use buttons to expand library descriptions", whose lines they change. "Underline links in rendered HTML" adds only the underline check.
- `diffLines.scss` is never created.
- In "Don't render empty headings on cards and broadcasts", the original commit had put a `GCard` test inside another test, so it failed there. It is now in its final place.

## Left in the fixes

Building the library columns in a function stays with the table columns fix, because it changes when their labels are translated.
