# Alt: refit on resize

`issue_25633_paired_names_narrow_26_2_alt_refit_on_resize` is the branch as it stood before the strict quality review's largest finding was applied: head `98d64df9cf3`, on the `jmchilton` remote.

It keeps the columns fitted to the grid with code of our own. `useAgGrid` takes a `refitOnResize` option, listens for the grid's size and column resize events, and calls `sizeColumnsToFit` again until the user drags a column. The workflow run form still forces a redraw when its Create tab is shown.

The working branch gives the columns `flex` and lets AG Grid do this. It differs in what a user sees in two ways:

- In a wide grid Discard and Status stay 65 px wide. In the alt they grow with the other columns.
- After the user drags a column, the other columns still follow the grid's width. In the alt all fitting stops.

Choose the alt to keep the workflow run form's files out of a `release_26.2` fix. Codex found three defects in its refit logic; all three are fixed there.
