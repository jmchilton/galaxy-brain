# The form for a pasted sample sheet doesn't fit a phone or a narrow window

Found by the `field_guides` agent while replaying the Galaxy Field Guides tutorial `sample-sheet-rnaseq` on an emulated phone. Not reviewed. John asked for this to be written up as an issue. Same findings, shorter: section 43 of [galaxy-findings.md](https://github.com/jmchilton/galaxy-field-guides/blob/main/docs/galaxy-findings.md).

## What happens

Run a workflow with a sample sheet input, then **Create** > **Pasted Table** > **Next**.

1. **The paste box is wider than its panel, on both sides.** The start of every pasted line is out of reach on the left, where nobody can scroll. The text above it and the header row button are cut off too.
2. **The table on the next page gives every column about 54 px.** No header shows a letter. The links show "h…" and the sample names "S…", so readers can't check which row they are labeling.

| | Phone, 412 px | Window, 800 px, history open |
| --- | --- | --- |
| Paste box | ![](paste-box-412.png) | ![](paste-box-800.png) |
| Table | ![](table-412.png) | ![](table-800.png) |

## Measurements

Browser: Chromium. Left and right edges in CSS pixels. "Visible" is the nearest ancestor that clips.

| Window | Layout | Paste box | Visible | Column widths in the table |
| --- | --- | --- | --- | --- |
| 412 | phone layout of #25498 | -75 to 487 | 0 to 412, scrolls 82 px to the right only | 54, 54, 54, 54 |
| 800 | normal, history open | **14 to 576** | 105 to 484, `overflow-x: hidden` | 53, 54, 54, 54 |
| 1000 | normal, history open | 114 to 676 | 105 to 684, fits | not opened fresh at this width |
| 1400 | normal, history open | 171 to 1018 | 105 to 1084, fits | 203, 204, 204, 204 |

At 54 px, a header has 0 px left for its text ("Element identifiers" needs 109), and a sample name needs 106 px of a 52 px cell. If the window is narrowed while the table is open, the columns keep their widths and the table scrolls sideways, which is easier to use than the refitted table.

Smaller, phone only, same form:

- One tap on a cell doesn't bring up a keyboard, a second one does.
- The wizard's numbered steps run off the right edge.
- The handle for widening a column is 8 px wide. Dragging it is the only way we found to read the names.
- "Type", "Reference" and "Collection Name" below the table overlap (see the table picture at 412 px).

## Where it was run

Everything ran on `dev` + [#25498](https://github.com/galaxyproject/galaxy/pull/25498) (Marius's open PR for a phone layout) at `1ba3d60718f`, base `45e37b0e79c1`. **The PR doesn't cause this:** its layout only applies below 768 px, and the 800 px window shows the same. It doesn't change `PasteData.vue`, `useAgGrid.ts`, `SampleSheetGrid.vue` or `GenericWizard.vue`. **Not run** on plain `dev` or on 26.2. In `release_26.2` at `fe84c387a65`, `PasteData.vue` and `GenericWizard.vue` are byte-identical, and `useAgGrid.ts` also calls `sizeColumnsToFit()`.

This is an emulated phone (412 x 839, touch), not a real one.

## Code

- `client/src/components/Collections/wizard/PasteData.vue`: `.paste-data { min-width: 576px; margin-right: -15px; margin-left: -15px }`.
- `client/src/composables/useAgGrid.ts`: the default resize is `gridApi.sizeColumnsToFit()`, with no minimum width per column.
- `client/src/components/Common/Wizard/GenericWizard.vue`: the numbered steps.

Other users of the same code: `BuildFileSetWizard.vue` (`PasteData`), and `RuleGrid.vue`, `FetchGrid.vue`, `DisplayCollectionAsSheet.vue` and `PairedOrUnpairedListCollectionCreator.vue` (`useAgGrid`). **Not checked:** whether they have the same problem.

## Ideas, not decisions

Drop the `min-width` or cap it at 100%. Give the columns a minimum width and let the table scroll sideways. AG Grid's `sizeColumnsToFit` accepts minimum widths (`defaultMinWidth`); check that for the version Galaxy uses.

## Duplicate search

`gh search issues --repo galaxyproject/galaxy --include-prs` for "sample sheet mobile", "sample sheet narrow width" and "PasteData width" gave nothing. That is a thin search; please do a proper one. #25498 is the obvious thing to cite.
