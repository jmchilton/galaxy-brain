Run via Claude Fable 5.2 at default effort.

Screenshots successfully obtained.

Recorded with Playwright at `f8cc6419c18` against this worktree's running servers. All images are 1280x1000 and live in `screenshots/` (gitignored). No test or product code was changed; the worktree is clean.

Run: `test_collection_builders.py`, `test_collection_sheet.py`, `test_data_landing.py`, `test_workflow_run.py` with `-k "paired or collection_sheet or sample_sheet or data_landing or fetch_grid"` — 21 passed, 1 skipped (`test_collection_input_sample_sheet_selected_while_importing`, needs the local test HTTP server).

## Before / after for the issue's screen

| Image | What it shows | Looks right? |
|---|---|---|
| `BEFORE_collection_builder_paired_list_narrow_grid.png` | Paired list builder, Upload panel open, one manually matched pair, with the branch's product changes reverted. The Dataset(s) cell shows only "FOF" / "RE\" — no dataset name at all. Headers "Discard" and "Status" are clipped to "D" and "S". | This is the bug in #25633. |
| `collection_builder_paired_list_narrow_grid.png` | Same screen and state on the branch. The cell reads "FORWARD 1: thisdoesnotmatc…" / "REVERSE 2: becausethename…". "List Identif.." is cut by the grid edge; Discard and Status are off to the right, reached by scrolling the grid sideways. | Yes. Names are readable and end in an ellipsis. No scrollbar is drawn (headless Chromium overlay scrollbars), so the picture alone doesn't show that the grid scrolls. |

How the before image was made: in the working tree only, the eight changed client product files (the `.vue` files and `useAgGrid.ts`; not `navigation.yml`, tests, or the new `pairedOrUnpairedRows.ts`) were checked out from the parent commit `ee5ddeca065`, `test_build_paired_list_columns_fit_grid_width` was run, and the files were restored. The test fails as expected at `the pair's forward dataset name is clipped out of view`, which is the assertion just ahead of the `narrow_grid` screenshot, so the image is the test's failure screenshot (`last.png`) from that same moment. Same viewport, same datasets, same steps as the after image.

## Paired list builder

| Image | What it shows | Looks right? |
|---|---|---|
| `collection_builder_paired_list_columns_refitted.png` | Same test after the Upload panel closes. Four columns — Dataset(s), List Identifier, Discard, Status — span the grid exactly. | Yes. Headers whole, no empty band. The names are still cut ("thisdoesnotmatch.fa…", "becausethenamesare…") while List Identifier, holding ".fasta", has room to spare — see below. |
| `collection_builder_paired_list_dragged_column_width_kept.png` | Two unpaired rows, Upload panel closed after Dataset(s) was dragged 30px wider. Dataset(s) is a little wider than in the refitted image and the other columns fill the rest. | Yes. Full names shown, headers whole, no empty band. The width difference is small to the eye. |
| `collection_builder_paired_list_swapped.png` | Narrow grid, pair swapped: "FORWARD 2: becausethename…" / "REVERSE 1: thisdoesnotmatc…". | Yes. |
| `collection_builder_paired_list.png` | Panel closed, auto-matched pair basename_1/2.fasta, identifier edited to "renamed". | Yes. Full names, headers whole, columns fill the grid. |
| `collection_builder_paired_list_manual_match.png` | Panel closed, manually matched pair. | Yes; same name truncation as the refitted image. |
| `collection_builder_paired_or_unpaired_list.png` | Paired-or-unpaired builder, Upload panel open: one pair ("commonprefix_1…" / "commonprefix_2.…") and one unpaired row with its full name. | Yes. Narrow grid scrolls; names readable. |

## Other grids

| Image | What it shows | Looks right? |
|---|---|---|
| `collection_sheet_view.png` | Collection sheet view beside the tool panel; Identifier, replicate, treatment. | Yes. Three equal columns fill the grid. |
| `collection_sheet_columns_without_tool_panel.png` | Same view with the tool panel closed. | Yes. Columns widened to fill. |
| `data_landing_fetch_grid_edited.png` | Data landing fetch grid beside the tool panel, Name edited; URL, Name, Type, Genome. | Grid is right: four columns fill it, the URL is cut with an ellipsis. Below the grid, where "View Request" normally is, there is a small empty outlined box — see below. |
| `data_landing_fetch_grid_without_tool_panel.png` | Same grid, tool panel closed. | Yes. Columns fill, URL shown whole, "View Request" button normal. |
| `workflow_run_sample_sheet_columns_with_tool_panel.png` | Workflow run form's sample sheet wizard beside the tool panel; URI, Element identifier, condition. | Yes. Columns fill; header reads "Element …". |
| `workflow_run_sample_sheet_columns_without_tool_panel.png` | Same, tool panel closed. | Yes. Columns fill, "Element identifier" whole, URI whole. |
| `workflow_run_sample_sheet_chipseq_table_full.png` | ChIP-seq sample sheet from URIs: seven columns in a 696px grid. | Works as designed, but cramped — see below. |
| `workflow_run_sample_sheet_from_collection_grid_full.png` | ChIP-seq sample sheet from a list of pairs: Identifier, Condition, Replicate, Control. | Yes. Four columns fill; header reads "Identifier (Uniq…". |

## Things for the reviewer to look at

None of these is a blocker.

- **Names still truncated in the wide builder.** With the Upload panel closed, a pair's names are cut at about 20 characters while List Identifier has about 100px unused. The flex split gives Dataset(s) roughly 350px of a 727px grid. Long real-world read names will be cut in the wide layout too.
- **Seven-column sample sheet.** In `workflow_run_sample_sheet_chipseq_table_full.png` every column sits at its minimum width (about 125px), so the headers read "URI 2 (…", "Elemen…" and the URI cells are cut. The grid is scrolled right because the test's last edit was in the last column, so the first column shows as ". (F…".
- **Empty box under the fetch grid.** In `data_landing_fetch_grid_edited.png` the "View Request" button appears as an empty outlined box right after a cell edit. It is outside the grid and not something this branch touches; not checked against the parent.

## Not kept

- `workflow_run_sample_sheet_chipseq_table_empty.png` and `workflow_run_sample_sheet_from_collection_grid.png` are taken mid-transition, before the grid renders, so they show no grid. These moments predate this branch and the `_full` images cover the same grids, so the tests were left alone.
- Seven other images from the run show no AG Grid (source selection, paste step, load error, and so on).
