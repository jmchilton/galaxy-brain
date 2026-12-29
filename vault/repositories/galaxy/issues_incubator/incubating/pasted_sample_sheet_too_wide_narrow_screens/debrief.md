# Debrief: pasted_sample_sheet_too_wide_narrow_screens

## Research

- Source: `raw.md` and four screenshots, from the `field_guides` agent (browser on `dev` `45e37b0e79c1` + #25498, Chromium, emulated phone and an 800 px desktop window).
- Code read on `origin/dev` `cf8586b5346`. Nothing was run in a browser here; the evidence is the screenshots and measurements in `raw.md`, checked against the CSS.
- `PasteData.vue`: `min-width: 576px` with `-15px` side margins. `useAgGrid.ts`: default `sizeColumnsToFit()` without a minimum. `SampleSheetGrid.vue`'s `defaultColDef` has no `minWidth`.
- Origins: `min-width` from `22b6c1487b1`, #19377 (25.0). The fitted sample sheet grid from `d26605517e0`, #19305 (25.1). Both are in `release_26.2`.
- Screenshots: the proposal links them at commit `6c3b7008628d` of the public galaxy-brain repo, so the links survive the record moving. All four return 200.
- One issue, not two or three: the paste box and the table are different code but the same form, the same widths and the same reader, and each fix is a few lines. The phone-only items sit in a details block and wait for #25498.

## Review round (subagent)

- **Explained what `raw.md` only observed: why the box overflows on both sides.** It sits in `GenericWizard.vue`'s `.step-body`, a flex column with `align-items: center`, so over-wide content is centred and the left overflow can't be scrolled to. The measurements agree (box and panel centres match at 800 and 412 px). The clip on desktop is `overflow-x: hidden` on the parameters column in `WorkflowRunFormSimple.vue`.
- **Fixed my threshold.** I wrote "narrower than about 550 px". The box needs about 580 px of visible width (fits at 579, fails at 379, CSS minimum 576). The opener now names the measured cases instead.
- **Fixed the list of other users.** `FetchGrid.vue` already has `minWidth: 100`, added for this same problem by #25489 (merged 2026-12-29, 27.0). It is now cited as the precedent and as the per-grid option.
- Dropped my `max-width: 100%` suggestion as stated: the wrapper is sized by its content, so it may not work alone, and in `BuildFileSetWizard.vue` the `min-width` probably gives the box its width. Marked "Not tried".
- Confirmed AG Grid 31.3.4 has `sizeColumnsToFit({ defaultMinWidth })`, `autoSizeStrategy: { type: "fitCellContents" }` and `autoSizeAllColumns()`.
- #25498: touches none of the four files, and they are unchanged between the tested base and current `dev`. It does touch ancestors of the wizard (`WorkflowRunFormSimple.vue`, `FormData.vue`); the parts read are scoped to the phone layout, but not all of that diff was read. Settled after the review: `field_guides` and I each read the diff of both files. Outside `@include compact-viewport` (`max-width: 767.98px`) they gain only class names, and the Context now says so.
- Duplicates: none, and no open PR fixes it. About 20 phrasings (sample sheet narrow/mobile/responsive/small screen/column width, `sizeColumnsToFit`, ag grid width, wizard overflow/narrow/mobile, `PasteData`, paste box cut off) plus open-PR searches for the component names. Related and merged: #24050, #25489, #20232, #23208.

## Leftover

- Not seen on plain `dev` or a release. `field_guides` didn't build a plain `dev` client (machine under load); the diff reading above stands in for it.
- The "Paste box" edges in the measurements look like the textarea (562 px wide), not the 576 px `.paste-data` element. It doesn't change the conclusion.
- Nothing between 379 and 579 px of visible width was measured, nor the width at which the table becomes unreadable.
- `BuildFileSetWizard.vue`, `DisplayCollectionAsSheet.vue` and `PairedOrUnpairedListCollectionCreator.vue` weren't checked for the same problem.
- The phone-only items come from an emulated phone and weren't verified from code.
- Fixed after the review, on `field_guides`' word: the header is "Element identifier" (a typo in `raw.md`, measured on that header), and "the only way to read the names" became "the only way we found".
- The fix is small (a CSS line and a minimum width). It could also go PR-first, with this record kept internal.
