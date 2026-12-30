Run on Opus 5.6 (`claude-opus-5-6`), on the then uncommitted shared card rule.

No defect in the rule. The new test had three mistakes, all fixed before it was first run: it left the tool panel open, skipped the "Configure workbook" step, and asked for 160 px cards where the reviewer expected 122 px. It now asks for 110 px, the rule's own minimum. Measured, the cards stack at 235 px.

The review also corrected the claim that nothing moves at 1280 px. That holds only with the tool panel closed, and it is open by default. John was told before the change was pushed; the measured widths are in the implementation debrief.

<details><summary>Review</summary>

1. **Low, `GenericWizard.vue:272-277`: rows change at 1280 px when the tool panel is open too** (`activityStore.ts:35`). Five source cards become 3+2 and four become 3+1. The history export wizard's four destinations should also become 3+1. This reads better, but contradicts "1280 px and up look the same".
2. **High, `test_upload_wizard_cards_narrow_window`:** the tool panel is open, so the center column is 111 px; cards would be about 122 px, under the 160 px limit; the "Configure workbook" step is missing, so the workbook cards never appear.

Checked by reading, no defect found: the rule outranks Bootstrap's in any load order; a card alone in a row can shrink below 110 px; below 576 px Bootstrap's stacked layout still applies; the sample sheet's source cards use `card-columns`, so the rule doesn't reach them; the only other decks are outside the wizards.

Not checked: any rendering; `ZipImportWizard.vue` and `CardEditWorkbook.vue`; whether another element uses the class `wizard`.

</details>
