# Alt: original scope

`issue_25633_paired_names_narrow_26_2_alt_original_scope` is the branch before the re-scope: head `de2328ced87`, three commits on `selenium_paired_list_swapped_26_2`, on the `jmchilton` remote.

It fixes the paired list builder only. That grid's columns get minimum widths and AG Grid `flex`, the pair cell gets per-line ellipsis and tooltips, and the workflow run form no longer forces a redraw of the builder.

The working branch also gives `FetchGrid`, `SampleSheetGrid` and `DisplayCollectionAsSheet` flexed columns with the 125 px minimum, through `FLEXED_COLUMN_DEFAULTS` in `useAgGrid`, and `useAgGrid` no longer fits columns by default. In the alt those three grids still fit their columns once, when the grid is ready: they keep empty space after a side panel closes, and squeeze their columns in a narrow window.

Choose the alt to keep a `release_26.2` fix to the one screen the issue names, and to leave the sample sheet grids to #25617's branch.
