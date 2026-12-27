Run via claude-fable-5-2 at default effort.

# Polish E2E tests: selenium_standalone_package

The two extraction toggle helpers now wait for the card to change instead of sleeping, the tests' sleeps after them are gone, and `test_extract_rename_input` checks the renamed card in the UI and takes a screenshot.

Two local commits on top of `f866d6c4e30`. Nothing pushed, no history rewritten.

| Commit | Change |
| --- | --- |
| `3891550baed` Wait for workflow extraction card toggles instead of sleeping | Helper waits in `navigates_galaxy.py`; five sleeps removed from `test_workflow_extraction.py`. |
| `42f667b652d` fixup! Move workflow extraction step helpers into NavigatesGalaxy | `test_extract_rename_input` asserts on the input card and takes a screenshot. |

## What changed

**`extract_workflow_toggle_output_star`.** It ended in `sleep_for(UX_RENDER)`. It now records whether the star has the `active` class, clicks, and waits (`_wait_on`, `UX_TRANSITION`) until that flips. It checks the same first star it clicked, so a job with several outputs is handled.

**`extract_workflow_toggle_job`.** It had no sleep, but every caller slept after it. It now records `is_selected()`, clicks, and waits for the checkbox to flip.

**Test sleeps.** With the helpers waiting, the four `sleep_for(UX_RENDER)` calls after `extract_workflow_toggle_job` went. The fifth followed a loop of script clicks on the remaining checked cards; it became `all_card_checkboxes_checked.wait_for_absent()`. `test_workflow_extraction.py` now has no sleeps.

**`test_extract_rename_input`.** It only checked the saved workflow through the API. It now also checks that the input card's text lacks the new name before the rename and has it after, and takes `workflow_extract_input_renamed`. Every other test in the class already takes screenshots; this was the only one over the input rename that did not.

**`input_card_by_hid`: kept.** It was unused. The card assertion above now uses it.

**Return types.** The five `extract_workflow_*` helpers the branch adds or moves got `-> None`.

## Checked, nothing to change

- No raw CSS or DOM selectors in the code the branch adds. The new helper and test go through `navigation.yml`.
- `data-input-hid` is the right decoration: the input cards had no stable handle before it. No further DOM or client refactor would help these tests.
- `extract_workflow_rename_output`, `extract_workflow_cancel_rename_output`, `extract_workflow_rename_input` and `workflow_run_wait_for_ok` already use waits only.
- The `UsesUploadActivity` mixin removals are mechanical.

## Test results

Playwright, against this worktree's own Galaxy (8090) and Vite (5180), one pytest process, serial. Both servers stopped afterwards.

`pytest -p no:asyncio -p no:postgresql` on `lib/galaxy_test/selenium/test_workflow_extraction.py::TestWorkflowExtractionSelenium::` with:

- `test_extract_rename_input`
- `test_extract_form_validation`
- `test_extract_cat1_workflow`
- `test_extract_toggle_job_subset`
- `test_extract_output_star_and_label_creates_workflow_output`
- `test_extract_cancel_rename_preserves_star_and_default_label`

6 passed in 354 s, one run. The `workflow_extract_input_renamed` screenshot shows the first input card titled "renamed input".

Not run: the Selenium backend (no chromedriver on this host), a repeat run for flakiness, `test_notebook_workflow_extraction.py` (it does not call the changed helpers), and mypy as CI runs it. `ruff`, `black` and `isort` are clean on both files.

## API changes affecting galaxy_ui_driver

No name or signature changed. Two behavior changes:

- `extract_workflow_toggle_job` and `extract_workflow_toggle_output_star` now block until the card shows the new state, and raise a timeout if it never flips. Before, a click that did nothing passed silently.
- `galaxy_ui_driver` does not call either. Its `workflow-extract` verb in `gxui/verbs.py` clicks the checkbox itself and uses raw Playwright locators (`#rename-modal-input …`, `#input-name-input`) for input renames. On restack it could use `extract_workflow_toggle_job` and the `workflow_extract.input_*` selectors instead. It renames inputs by position, not hid, so `extract_workflow_rename_input` does not fit as is.

Nothing here touches `context.py`, `cli.py` or the package metadata, so nothing new against #24137.

## Not acted on

- `navigate_to_workflow_extraction` sleeps `UX_TRANSITION` before waiting for the form. It predates the branch. Several tests count cards with `.all()` straight after it, so the sleep may be covering card loading; removing it needs a wait on the cards and a run of the whole extraction suite.
- `upload_activity_helpers.py`, which the branch only moves, has one sleep (`ExploreZipContext.search_for`) and about ten raw selectors: `#local-file-input`, `[data-label=…]`, `.upload-method-inline-content`, `.zip-file-selector .g-card`, `.selection-dialog-modal`. Worth a follow-up now that the module is library API; too large for this pass.
- `extract_workflow_label_step` stays in the test class. It takes a screenshot mid-flow and nothing outside the test uses it.
