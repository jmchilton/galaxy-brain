# Paired list builder hides both dataset names of a pair when a side panel is open

In a 1280 px wide window with a side panel such as Upload or Tools open, a paired row in the list of pairs builder shows neither dataset's name, so a user can't check what was paired or which one is forward.

<img width="800" alt="The paired list builder with the Upload panel open. The paired row shows a drag handle, the swap and unpair icons, and then only the letters FO and RE." src="https://raw.githubusercontent.com/jmchilton/galaxy-brain/358969c811c315a7e857fc20349b2944212dc64f/vault/repositories/galaxy/issues_incubator/incubating/paired_builder_pair_names_clipped/paired-row-names-clipped.png">

The row in the picture is a pair of `thisdoesnotmatch.fasta` (forward) and `becausethenamesarentalike.fasta` (reverse). All that is left of them is the start of the words "FORWARD" and "REVERSE".

- **Swap can't be checked.** The row looks the same before and after a click on it.
- **Nothing says that text is missing.** There is no "…" and no tooltip with the names.
- **Closing the side panel doesn't help.** The grid gets wider, but its columns keep their widths and the new space stays empty. Reset, swap and unpair don't fit the columns again either. A user has to drag the column wider, or go **Back** and **Next** to rebuild the grid, which loses pairs made by hand.

To reproduce: upload two datasets with unrelated names, leave the Upload panel open, select both in the history, choose **Advanced Build List** from the selection menu, then **List of Paired Datasets** > **Next** > **Next**, and click the link icon on each of the two rows to pair them.

<details><summary>Measurements</summary>

Chrome, 1280 x 800 viewport, `release_26.2` at `445a341bf1d`, Upload panel open. The grid is 399 px wide.

| Column | Width |
| --- | --- |
| Dataset(s) | 149 px |
| List Identifier | 150 px |
| Discard | 49 px |
| Status | 49 px |

In the Dataset(s) cell of a paired row, the buttons start at 51 px and the text at 119 px, which leaves 7 px for text. The forward dataset's name would start at 197 px, 48 px past the edge of the cell.

From the column proportions, the first letters of a name appear once the grid is wider than about 580 px. That threshold is calculated, not measured.

After closing the panel the grid is 699 px wide, the columns are still 149, 150, 49 and 49 px, and 300 px of the grid is empty. By the same calculation, columns fitted to 699 px would still show only about 40 px of each name.

Four statements come from reading the code and weren't tried: a swapped row looks the same; Reset, swap and unpair don't fit the columns again; dragging the column wider shows the names; and so does going Back and Next.

</details>

<details><summary>Why</summary>

- `PairedOrUnpairedListCollectionCreator.vue` gives the Dataset(s) column no width or minimum width, so it gets the same share of the grid as List Identifier. Automatically paired rows use the same cell.
- `useAgGrid.ts` fits the columns to the grid once, when the grid is ready, and not when the grid's width changes.
- `PairedDatasetCellComponent.vue` puts two large icon buttons and the word "FORWARD" or "REVERSE" before each name.
- The cell's `text-overflow: ellipsis` is on `.text-container`, a flex column whose lines are child elements, so it never applies to them.

</details>

## Context

Bug discovered while working on 🌿[`selenium_paired_list_swapped_26_2`](https://github.com/jmchilton/galaxy/tree/selenium_paired_list_swapped_26_2), which fixes a Selenium test that failed because the names aren't visible; the test now closes the Upload panel first. Bug related to 🎯 #25617 - the same column fitting makes the sample sheet table unreadable in a narrow window, but the minimum width proposed there is too small to show a pair's names.

## Proposed Approach

Give the columns minimum widths, with room in Dataset(s) for the buttons, the label and a useful part of the name, so that a narrow grid scrolls sideways instead of hiding the names, and shorten long names with "…" and a tooltip.

<details><summary>Approach details</summary>

- Set `minWidth` on the Dataset(s) column in `PairedOrUnpairedListCollectionCreator.vue`. About 330 px would leave roughly 110 px for each name.
- Give the identifier columns a `minWidth` too, or the fit squeezes them to make room. The unmerged [branch for #25617](https://github.com/jmchilton/galaxy/tree/issue_25617_sample_sheet_narrow_26_0) uses 125 px. In a 399 px grid, List Identifier is then partly out of view, and Discard and Status fully, until the user scrolls.
- Put the ellipsis on each line of the pair cell and add a `title` with the full dataset name.
- Fit the columns again when the grid's width changes. This is small and could be done separately.
- `test_build_paired_list_swapped` can then stop closing the Upload panel, which makes it cover the narrow layout under Selenium. Playwright doesn't catch this bug, because its visibility check ignores clipping.

None of this has been tried.

</details>

## Alternative Approaches

The pair cell could be made more compact instead, which keeps every column in view but changes how the builder looks at all widths. We prefer the minimum width because it only changes the layout that is broken; the two can also be combined.

<details><summary>Alternatives In Detail</summary>

### Alternative: A more compact pair cell

<details><summary>Description</summary>

#### Details

Use smaller or stacked buttons, and shorten or drop the "FORWARD" and "REVERSE" labels. In the measured cell the buttons take 68 px and the label 78 px of the 197 px before the name.

#### Why the proposed approach is preferred

Smaller buttons are harder to hit, and the labels say which dataset is which. Even with both gone, a 149 px column would leave only about 75 px for the name.

</details>

</details>
