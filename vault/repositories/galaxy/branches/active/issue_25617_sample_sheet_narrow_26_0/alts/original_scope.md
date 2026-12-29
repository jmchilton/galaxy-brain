# Original scope

Branch: `issue_25617_sample_sheet_narrow_26_0_alt_original_scope`

Fixes only what the issue proposes: the paste box takes the width of its wizard step, and grids that fit their columns keep each one at least 125 px wide and scroll sideways. It has four commits: baseline tests, `set_window_size`, the `useAgGrid` refactor and the fix.

The parent has the same four changes and adds:

- the SCSS fix for the collection wizards' style blocks, cherry-picked from 26.1;
- wizard steps that wrap when they don't fit on one row, in all seven wizards, with the wizard's navigation simplified first and unit tests for it;
- source cards, workbook cards and table options that fit an 800 px window in the sample sheet wizard.
