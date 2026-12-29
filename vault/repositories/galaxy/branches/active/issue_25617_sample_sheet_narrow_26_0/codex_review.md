Run via gpt-6.2-sol at high effort.

# Codex review

Six findings on a1df31f374b, none about data or behavior. One was acted on: at 800 px the workbook step's three cards were 52 px wide and 1,789 px tall. They now wrap, and the narrow layout test covers them.

Not acted on:

- **Columns keep their width when a side panel opens or closes.** True, and the same before this branch, which fitted columns only when the grid was ready. Refitting would discard widths the user has dragged.
- **Steps, and the type and reference menus, still stick out with both side panels open at 800 px.** True. The center column is then about 100 px wide, and nothing on the page fits.
- **`set_window_size` sets the window on Selenium and the viewport on Playwright.** True, and the docstrings say so. They differ only when the browser window has side borders, which it doesn't in CI or under Xvfb.
- **Both users of `PasteData` add their own full-width wrapper.** That is how this wizard's other full-width steps are written.

<details><summary>Review</summary>

Reviewed a1df31f374b against `release_26.0`.

1. **P1, `SampleSheetGrid.vue:125`: the sheet grid keeps stale column widths when the history panel changes size.** At 800 px with the history open, four columns are fitted to 125 px each. Close the history and they stay at 125 px, leaving unused space on the right.
2. **P2, `GenericWizard.vue:241`: a single wide step can still overflow the wizard header.** Wrapping moves whole steps, and a step's label doesn't wrap. Scenario: 800 px with the history and tools panels both open.
3. **P2, `SampleSheetGrid.vue:644`: the type and reference controls still overflow a narrow step**, because `UploadSelect.vue:78` sets a 150 px width. Same scenario.
4. **P2, `UploadSampleSheet.vue:27`: the workbook instructions still squeeze three cards into the narrow step.** Scenario: 800 px with the history open, choose External Workbook, click Next.
5. **P2, `has_driver.py:175`: the resize helper sets different dimensions on Selenium and Playwright.** In a headed browser with a side border, an 800 px window leaves a narrower viewport.
6. **P3, `PasteData.vue:55`: the paste box's full-width behavior is duplicated in its callers**, `SampleSheetWizard.vue:411` and `BuildFileSetWizard.vue:304`.

**Coverage limits Codex reported:** its local shell failed to start, so it reviewed the supplied diff and the same commit on the published branch. It didn't run the browser tests.

</details>
