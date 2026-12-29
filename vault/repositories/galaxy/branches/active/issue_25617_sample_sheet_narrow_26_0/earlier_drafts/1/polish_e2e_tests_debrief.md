# E2E polish debrief

Run via Opus 5.6 at high effort.

The narrow window test now resizes through a shared driver method, and its two screenshots were checked; nothing else needed changing.

## Checked

- **Selectors:** the tests have no CSS or DOM selectors of their own; all come from `navigation.yml`.
- **Sleeps:** none.
- **Screenshots:** the narrow test takes one of the paste box and one of the table. I looked at the Playwright pair: the box sits inside its step, and both sample names can be read in full. The existing ChIP-seq test already takes screenshots of this form at the default size.
- **Screenshot size:** 800 x 900 on Playwright, 800 x 700 on Selenium, where the window height includes the browser's toolbars. Only the width matters here.

## Decided against

- **A `data-description` for the wizard step.** `.wizard .step-content` is the element whose edges the test compares, and the neighbouring wizard selectors use classes too.
- **A shared helper for choosing a source and clicking Next.** Two older ChIP-seq tests repeat those two calls, but they are already `navigation.yml` calls, and one test takes screenshots around them. A helper would save one line each and change tests this branch doesn't otherwise touch.
- **Moving `WORKFLOW_SAMPLE_SHEET_INPUT` to `workflow_fixtures.py`.** Only this file uses it.
- **Refactoring the client.** The branch targets `release_26.0`, not `dev`.

## Seen in the screenshots

- The numbered wizard steps still run off the right edge at 800 px. The initial debrief already lists this as left out.
- The "Element identifier" header is shortened to "Elemen…" at 125 px. The sample names below it are not.
