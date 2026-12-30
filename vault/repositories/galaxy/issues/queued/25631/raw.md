# Raw: every place the field guides need a mouse

John asked for every place Galaxy needs a mouse in the field guides, and for one issue that would remove them all. Sources: galaxy-field-guides `main` at `9fcd348` and its open PR #11. Guide runs used Galaxy `release_26.2` at `fe84c387a65`. Code checked on `dev` at `e5a2d71a4f2` and `release_26.2` at `30c72493f83`.

This list was built directly from the run records. field_guides-6 made its own list from the same records, and the two agree on every blocker. Its additions are marked below.

## A. Blocks a keyboard user: tried with keys, failed, still in dev

| Control | Where | Guide | Evidence |
|---|---|---|---|
| Datasets / Collections | Rule Based Data Import, `CreatingWhat.vue` | workbook-import 2.3 | docs/galaxy-findings.md finding 5 |
| External Workbook and the other source cards | same wizard, `SourceFrom*.vue` | workbook-import 2.4 | finding 5 |
| Pasted Table, An Existing Collection and the other source cards | sample sheet builder, `SourceFrom*.vue` | sample-sheet-rnaseq 3.2 to 3.6, own data, final task. From field_guides-6: also airway-paired-rnaseq 2.3, fly-copper-rnaseq 2.7 and yeast-oxygen-rnaseq 2.5, which all choose An Existing Collection | finding 15 |
| Select collection card | sample sheet builder, `SelectCollection.vue` | sample-sheet-rnaseq, own data | runs/sample-sheet-rnaseq/2026-12-27-explore-12/findings.md |
| Rows (names) in the collection picker | `SelectionList.vue`, galaxy-ui `GTable.vue` clickable rows | same | same |
| Text or code cell in the notebook editor: Tab, Shift+Tab and Escape don't leave | `CellCode.vue` (Ace) | notebook-to-workflow section 3 | finding 8 |
| Box of a tool in the workflow editor can't take focus | `Node.vue`, `keyup.enter` on elements that can't be focused | notebook-to-workflow, own data and final task | finding 13 |

Workarounds: a finished table through "Already have a completed workbook?" (sample sheets); Text view, or Shift+Tab to Collapse Editor (notebook); Enter twice on "Output will be visible in history" (workflow box). For workbook-import, the upload arrow beside the title takes a filled-in workbook. It did nothing in the tested build, was fixed by #24113 (dev) and #25552 (release_26.2), and its use by keyboard is read from the code only. None for An Existing Collection.

## B. Works by keyboard but does damage

- Enter on **Connect output** disconnects the existing connection (finding 13). `ConnectionMenu.vue` acts on `keyup.enter`, so the keyup of the Enter that opened the menu lands on its first entry. The file is identical in fe84c387a65 and dev.
- Tab after the last column of the sample sheet grid goes to the next row's Element identifier, and typing overwrites it (finding 14). Left out of the proposal: it affects mouse users as much.

## C. Mouse-only in 26.2, fixed in dev

Flat List and the other collection type cards, and Rule Builder: `WhichBuilder.vue`, `WhichWorkbookCollectionType.vue`. #24055 moved them to `CollectionTypeCards.vue` with role, tabindex and Enter/Space. Not in release_26.2.

## D. Guides say or suggest a mouse, but it isn't shown

- evo2-finetuning **Create new history**, **Upload from Computer**, **Upload file**, **Workflow Run Settings**. The runs gave up after 24 Tabs from one position, and their labels.md says this proves nothing.
  - Create new history and Upload from Computer worked by keyboard in runs/sample-sheet-rnaseq/reviews/2026-12-27-accessibility-1.md, runs/workbook-import/reviews/2026-12-27-accessibility-2.md and finding 5.
  - Upload file worked by keyboard too, as step 2.6 of sample-sheet-rnaseq, in runs/sample-sheet-rnaseq/reviews/2026-12-27-accessibility-2.md (found by field_guides-6). It is a clickable `GCard`: role button and tabindex 0 in 26.2, a real button in dev.
  - Workflow Run Settings is a plain `GButton`. No keyboard try found either way.
  - PR #11 turns these into "require a mouse or trackpad" in the frontmatter and the introduction. That is wrong for the first three.
- fly, yeast and airway: "double-click the Condition cell". Nobody tried keys. Tab reached the cells of the similar workbook grid. Needs a try.
- fly's run-selection checkbox is on BRC Analytics, not Galaxy, and works with Space.

## E. Same code, not in a guide

Destination cards in `HistoryExportWizard.vue` and `InvocationExportWizard.vue`, format cards in `ExportFormatSelector.vue`, `SelectDataset.vue`, and other tables with `clickable-rows`. Read in the code, not tried.

## Reproduction on dev

Throwaway vitest on `e5a2d71a4f2`: mounted each component, counted focusable elements, sent keydown Enter and Space, then clicked.

| Component | Focusable | Events from keys | Events from click |
|---|---|---|---|
| CreatingWhat (2 cards) | 0 | 0 | 2 |
| Six SourceFrom* cards, each | 0 | 0 | 1 |
| SelectCollection | 0 | 0 | not measured, opens a mocked dialog |
| SelectionList leaf row | 0 | 0 | 1 |
| Control: WhichWorkbookCollectionType (5 cards) | 5 | 10 | 5 |

The notebook, workflow box and Connect output problems were not rerun on dev. `CellCode.vue`, `Node.vue` and `ConnectionMenu.vue` are unchanged since the build they were seen on.
