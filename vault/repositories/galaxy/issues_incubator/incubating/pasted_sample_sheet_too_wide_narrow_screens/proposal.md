# Pasted sample sheet form is cut off and unreadable in a narrow window or on a phone

In an 800 px wide window or on a phone, the sample sheet wizard's paste box is cut off on both sides and the table on the next step squeezes every column to about 54 px.

Run a workflow with a sample sheet input, then **Create** > **Pasted Table** > **Next**.

| | Window 800 px wide, history panel open | Phone, 412 px |
| --- | --- | --- |
| Paste box | <img width="380" src="https://raw.githubusercontent.com/jmchilton/galaxy-brain/6c3b7008628d6c748e30b4d8028e473ae5a48a19/vault/repositories/galaxy/issues_incubator/incubating/pasted_sample_sheet_too_wide_narrow_screens/paste-box-800.png"> | <img width="220" src="https://raw.githubusercontent.com/jmchilton/galaxy-brain/6c3b7008628d6c748e30b4d8028e473ae5a48a19/vault/repositories/galaxy/issues_incubator/incubating/pasted_sample_sheet_too_wide_narrow_screens/paste-box-412.png"> |
| Table | <img width="380" src="https://raw.githubusercontent.com/jmchilton/galaxy-brain/6c3b7008628d6c748e30b4d8028e473ae5a48a19/vault/repositories/galaxy/issues_incubator/incubating/pasted_sample_sheet_too_wide_narrow_screens/table-800.png"> | <img width="220" src="https://raw.githubusercontent.com/jmchilton/galaxy-brain/6c3b7008628d6c748e30b4d8028e473ae5a48a19/vault/repositories/galaxy/issues_incubator/incubating/pasted_sample_sheet_too_wide_narrow_screens/table-412.png"> |

1. **The paste box is wider than its panel, on both sides.** The start of every pasted line is off the left edge, where nothing scrolls. The help text above it and the header-row button are cut off too.
2. **The table gives every column about 54 px.** No header shows a single letter. The links read "h…" and the sample names "S…", so a user can't tell which row they are labelling.

An 800 px window with the history panel open is an ordinary half-screen laptop window, so this isn't only a phone problem.

<details><summary>Measurements</summary>

Chromium. Left and right edges in CSS pixels. "Visible" is the nearest ancestor that clips.

| Window | Paste box | Visible | Column widths in the table |
| --- | --- | --- | --- |
| 412, phone layout of #25498 | -75 to 487 | 0 to 412, scrolls 82 px to the right only | 54, 54, 54, 54 |
| 800, history open | 14 to 576 | 105 to 484, `overflow-x: hidden` | 53, 54, 54, 54 |
| 1000, history open | 114 to 676 | 105 to 684, fits | not measured |
| 1400, history open | 171 to 1018 | 105 to 1084, fits | 203, 204, 204, 204 |

The paste box needs about 580 px of visible width: it fits with a few pixels to spare at 579 px and is cut off at 379 px. Nothing in between was measured, and neither was the width at which the table becomes unreadable.

At 54 px a header has 0 px left for its text ("Element identifier" needs 109 px), and a sample name needs 106 px of a 52 px cell. If the window is narrowed while the table is already open, the columns keep their widths and the table scrolls sideways, which is easier to use than the freshly fitted table.

</details>

<details><summary>Why</summary>

`client/src/components/Collections/wizard/PasteData.vue` fixes a minimum width and pulls the box outwards on both sides:

```scss
.paste-data {
    min-width: 576px;
    display: flex;
    flex-flow: row wrap;
    margin-right: -15px;
    margin-left: -15px;
}
```

The wizard centres each step's content (`.step-body { align-items: center }` in `GenericWizard.vue`), so content wider than the panel sticks out equally on the left and the right, and a browser can't scroll to what sticks out on the left. The help text shares the paste box's wrapper and moves with it. On the desktop layout the form's column has `overflow-x: hidden` (`WorkflowRunFormSimple.vue`), so the right side can't be reached either. This reading of the code matches the measurements: the box is centred on the visible area in both narrow cases.

`client/src/composables/useAgGrid.ts` fits all columns into whatever width the grid has, with no lower limit, and `SampleSheetGrid.vue`'s column definitions set no `minWidth`:

```ts
const resize = forceGridSize ?? (() => gridApi.value?.sizeColumnsToFit());
```

`FetchGrid.vue` uses the same fit but got `minWidth: 100` in its `defaultColDef` for this reason in 🔀 #25489.

</details>

<details><summary>Smaller problems on the same form, phone only</summary>

- One tap on a cell doesn't bring up the keyboard, a second one does.
- The wizard's numbered steps (`GenericWizard.vue`) run off the right edge.
- The handle for widening a column is 8 px wide, and dragging it is the only way we found to read the names.
- "Type", "Reference" and "Collection Name" below the table overlap (see the phone table picture).

</details>

## Context

Bug found while replaying a [Galaxy Field Guides](https://github.com/jmchilton/galaxy-field-guides) tutorial on an emulated phone (412 x 839, touch; not a real device). Related to 🔀 #25498, the open PR for a phone layout: everything was run on `dev` at `45e37b0e79c1` plus that PR. The PR doesn't cause this. Its phone layout only applies below 768 px, the 800 px window has the normal desktop layout and shows the same problem, and the PR doesn't touch `PasteData.vue`, `useAgGrid.ts`, `SampleSheetGrid.vue` or `GenericWizard.vue`. It does touch two ancestors of the wizard, `WorkflowRunFormSimple.vue` and `FormData.vue`, but above 768 px it only adds class names there: every new style rule for them sits inside its phone media query (`max-width: 767.98px`). The `min-width` came with 🔀 #19377 (25.0) and the fitted sample sheet grid with 🔀 #19305 (25.1); `release_26.2` has both. Not run on plain `dev` or on a release branch; those four files are the same on current `dev` as on the commit tested.

`PasteData` is also used by `BuildFileSetWizard.vue`, and the default `useAgGrid` sizing, without a minimum width, by `DisplayCollectionAsSheet.vue` and `PairedOrUnpairedListCollectionCreator.vue`. Those were not checked in a browser.

## Proposed Approach

Let the paste box be as wide as its panel and no wider, and give fitted columns a minimum width so that a narrow table scrolls sideways instead of collapsing.

<details><summary>Approach details</summary>

- `PasteData.vue`: stop forcing 576 px when the panel is narrower, and drop the negative margins. The wrapper around the box is sized by its content, so `max-width: 100%` on the box alone may not be enough, and in `BuildFileSetWizard.vue`, which has no help text, the `min-width` is probably what gives the box its width. Not tried.
- `useAgGrid.ts`: pass a minimum to the default fit, `sizeColumnsToFit({ defaultMinWidth: … })`, which AG Grid 31.3 (the version in `client/package.json`) accepts. That covers every grid using the default. Or give `SampleSheetGrid.vue`'s `defaultColDef` the `minWidth: 100` that `FetchGrid.vue` has, for that grid only. Either way the grid scrolls sideways once the columns no longer fit, as it does today when the window is narrowed with the table open.
- Check the other users of `PasteData` and `useAgGrid` listed above at the same widths.
- The phone-only items are separate and can wait for #25498.

</details>

## Alternative Approaches

The grid could size columns to their content (`autoSizeStrategy: { type: "fitCellContents" }`) instead of fitting them to the grid's width with a floor. That reads best when there are few columns, but it changes how every sheet looks at normal widths too, where today's fit works well. A minimum width only changes the case that is broken.

<details><summary>Alternatives In Detail</summary>

### Alternative: Size columns to their content

<details><summary>Description</summary>

#### Details

Replace `sizeColumnsToFit()` with AG Grid's `autoSizeAllColumns()` or the `fitCellContents` auto-size strategy, and let the grid scroll sideways whenever content is wider than the panel.

#### Why the proposed approach is preferred

It changes wide layouts that aren't broken: columns would no longer fill the grid, and long URIs would push the metadata columns out of view. A minimum width keeps the current look above the threshold.

</details>

</details>
