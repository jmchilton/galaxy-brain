Run via gpt-6.3-astra at the effort Codex reported as "none".

# Codex review debrief

Codex found nothing wrong with the backport itself, so no code changed. It reported four bugs in code that the repaired icons now reach, and one reuse note. All five are the same on `dev`, so they belong in separate fixes there, not in a backport that should match upstream. They are for John to decide on.

Codex could not run git or read local files in its sandbox on this host. The first run reviewed nothing. The second run had the diff pasted into the prompt and read the surrounding code from GitHub at `6724495c325`. It ran no tests. The diff it saw had the first version of the new test; the later simplification of that test was not reviewed by Codex.

Not acted on:

- **Swap, then Unpair or Remove, corrupts the paired list builder (confirmed by reading).** `onSwap` in `PairedOrUnpairedListCollectionCreator.vue:859` exchanges forward and reverse in place, but the row keeps the id built from the old forward dataset (`pairedRow`, line 271). `onRemove` (line 800) builds the id from the new forward dataset, finds no row, and returns `null`. Remove then does nothing, and Unpair adds two unpaired rows at the top while the pair stays. `release_26.1` has the same code, and `dev` is identical to 26.2 here. On 26.2 the swap icon did nothing before this branch, so the branch makes the bug reachable again.
- **A second workbook uploaded from the header keeps the first one's mapping (plausible, not run).** `RuleCollectionBuilder` reads `initialMapping` once in `data()` (line 763) and the wizard gives it no `key`, so a second upload while on the rule builder step replaces the rows but not the mapping.
- **A workbook with headers and no rows breaks the rule builder (plausible, not run).** `handleUploadedData` goes to the rule builder without the `hasData` check in `fetchWorkbooks.ts`, and `RuleCollectionBuilder.vue:1259` reads `initialElements[0]`.
- **A rejected drop leaves the icon highlighted (confirmed by reading).** `handleDrop` in `useWorkbooks.ts` returns before `isDragging.value = false` for a wrong extension or a file over 10 MB.
- **The two copy buttons repeat `CopyToClipboard.vue`.** True of `DatasetSource.vue` and `ExportLink.vue`; it is how upstream wrote them.

## Details

<details>
<summary>Codex findings as reported</summary>

```json
{
  "coverage": {
    "files_reviewed": [
      "client/src/compat-config.js",
      "client/src/compat-config.test.ts",
      "client/src/components/Collections/BuildFileSetWizard.test.ts",
      "client/src/components/Collections/BuildFileSetWizard.vue",
      "client/src/components/Collections/common/CellDiscardComponent.vue",
      "client/src/components/Collections/common/PairedDatasetCellComponent.test.ts",
      "client/src/components/Collections/common/PairedDatasetCellComponent.vue",
      "client/src/components/Common/FilterObjectStoreLink.vue",
      "client/src/components/DatasetInformation/DatasetSource.vue",
      "client/src/components/HistoryExport/ExportLink.test.ts",
      "client/src/components/HistoryExport/ExportLink.vue",
      "client/src/components/SchemaOrg/OrganizationForm.vue",
      "client/src/components/SchemaOrg/PersonForm.vue",
      "client/src/components/BaseComponents/GButton.vue",
      "client/packages/ui/src/components/GButton.vue",
      "client/packages/ui/src/index.ts",
      "client/packages/ui/src/directives/vGTooltip.ts",
      "client/src/components/CopyToClipboard.vue",
      "client/src/utils/clipboard.js",
      "client/src/components/SchemaOrg/ThingFormMixin.js",
      "client/src/components/Collections/PairedOrUnpairedComponents.ts",
      "client/src/components/Collections/PairedOrUnpairedListCollectionCreator.vue",
      "client/src/components/Collections/common/useWorkbooks.ts",
      "client/src/components/Collections/wizard/HiddenWorkbookUploadInput.vue",
      "client/src/components/Collections/wizard/UploadFetchWorkbook.vue",
      "client/src/components/Collections/wizard/fetchWorkbooks.ts",
      "client/src/components/Collections/wizard/workbook-dropzones.scss",
      "client/src/components/Collections/SampleSheetWizard.vue",
      "client/src/components/Common/Wizard/GenericWizard.vue",
      "client/src/components/Common/Wizard/useWizard.ts",
      "client/src/components/RuleCollectionBuilder.vue",
      "client/src/composables/fileDrop.ts",
      "client/src/utils/navigation/navigation.yml",
      "client/tests/vitest/helpers.js",
      "client/tests/vitest/setup.ts",
      "lib/galaxy_test/selenium/test_collection_builders.py",
      "test/integration_selenium/test_history_export_legacy.py",
      "lib/galaxy/webapps/galaxy/api/tools.py",
      "lib/galaxy/tools/fetch/workbooks.py"
    ],
    "notes": "Read all changed hunks and new tests from the supplied diff. Local file access failed during sandbox initialization. Read the existing changed components and surrounding implementation from GitHub at base commit 6724495c325, including relevant sections of the larger wizard, grid, navigation, test and backend files. No tests, builds, type checks or installs were run. The behavioral findings concern existing callback logic exposed by the newly working controls."
  },
  "findings": [
    {
      "severity": "P1",
      "category": "correctness",
      "file": "client/src/components/Collections/common/PairedDatasetCellComponent.vue",
      "line": 111,
      "title": "Swapping a pair breaks subsequent unpair and discard actions",
      "detail": "The newly enabled swap action calls onSwap in PairedOrUnpairedListCollectionCreator.vue, which exchanges forward and reverse without updating the row ID. pairedRow assigns the ID from the original forward dataset, while onRemove at lines 800–826 reconstructs it from the current forward dataset. After a swap, removal cannot find the row. onUnpair then inserts two unpaired rows despite the failed removal. The new tests mock both callbacks and miss this interaction.",
      "failure_scenario": "Start with a pair whose forward ID is A and reverse ID is B. Click Swap and then Unpair. The row still has ID pair:A, but removal looks for pair:B. The original pair remains alongside two new unpaired rows containing the same datasets. Clicking Remove after Swap also leaves the pair in place.",
      "confidence": "certain"
    },
    {
      "severity": "P1",
      "category": "correctness",
      "file": "client/src/components/Collections/BuildFileSetWizard.vue",
      "line": 284,
      "title": "Replacing a workbook from the header retains the previous workbook's column mappings",
      "detail": "The header remains available on the rule-builder step. handleUploadedData replaces parsedWorkbookUploadProps and calls wizard.goTo('rule-builder'), but the already mounted RuleCollectionBuilder has no key that changes with the upload. RuleCollectionBuilder.vue initializes mapping from initialMapping in data() at lines 763–817 and has no watcher for subsequent initialMapping changes. Its hotData computed property does consume the new initialElements, leaving new rows paired with old mappings and rules.",
      "failure_scenario": "In standalone mode, upload a workbook with URL in column A and Name in column B. While viewing the rule builder, use the restored header shortcut to upload a second workbook with Name in A and URL in B. The table updates to the second workbook while the URL mapping still points at column A, producing an incorrect import configuration.",
      "confidence": "certain"
    },
    {
      "severity": "P2",
      "category": "correctness",
      "file": "client/src/components/Collections/BuildFileSetWizard.vue",
      "line": 285,
      "title": "Uploading a header-only workbook crashes the rule builder",
      "detail": "The restored shortcut passes every successful parse response to handleUploadedData without checking for rows. The backend parser in lib/galaxy/tools/fetch/workbooks.py accepts valid column headers with zero data rows. forBuilder returns an empty initialElements array, and RuleCollectionBuilder.vue:1259 calls this.initialElements[0].forEach on undefined. The existing hasData helper in fetchWorkbooks.ts can reject this input before advancing.",
      "failure_scenario": "Drop an XLSX file containing a valid URL header and no data rows onto the upload icon in standalone mode. Parsing succeeds, the wizard advances, and rendering the rule grid throws a TypeError instead of displaying a validation error.",
      "confidence": "certain"
    },
    {
      "severity": "P2",
      "category": "correctness",
      "file": "client/src/components/Collections/BuildFileSetWizard.vue",
      "line": 285,
      "title": "Rejected workbook drops leave the upload icon highlighted",
      "detail": "The dragover listener sets isDragging to true. In useWorkbooks.ts, handleDrop returns early for an invalid extension or a file over 10 MB before resetting isDragging. The dropzone consequently retains its dashed highlight after the drop has ended.",
      "failure_scenario": "Drag a CSV file or an 11 MB XLSX file over the header icon and release it there. The validation error appears, but the icon remains highlighted until another drag interaction clears the flag.",
      "confidence": "certain"
    },
    {
      "severity": "P3",
      "category": "reuse",
      "file": "client/src/components/DatasetInformation/DatasetSource.vue",
      "line": 41,
      "title": "The new clipboard buttons duplicate the existing CopyToClipboard component",
      "detail": "client/src/components/CopyToClipboard.vue already implements a transparent, icon-only GButton with configurable text, notification message, title and size. DatasetSource.vue reconstructs that behavior with copyLink and a button. ExportLink.vue:25 also reconstructs it with a different icon. Reuse the existing component for DatasetSource and consider an icon option or slot for ExportLink if its link glyph must be preserved.",
      "failure_scenario": "No current runtime failure. This is a concrete reuse issue requested separately in the review. Clipboard button behavior is now maintained in three implementations.",
      "confidence": "certain"
    }
  ]
}
```

</details>
