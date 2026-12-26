Run via claude-fable-5-2 at unknown effort.

# Test challenges debrief

Branch `backport_24113_icon_listeners_26_2` at `f7d2a113764`, base `origin/release_26.2` (`6724495c325`).

No test was changed. The branch has 7 vitest tests in 4 files: 6 from upstream in commits 1-4, which must stay as upstream wrote them, and 1 of ours in commit 5. All 7 pass on the branch. On `release_26.2` code 5 fail and 2 pass.

## Not acted on

- **Three upstream tests fail on unfixed code before their assertion.** `ExportLink.test.ts` and both `PairedDatasetCellComponent.test.ts` tests look up a `<button>` that only exists after the fix, so on `release_26.2` they stop with `Cannot call trigger on an empty DOMWrapper` and never reach `expect`. They still fail without the fix, but for a missing element, not a lost click. Not changed, because commits 1-4 stay byte-for-byte as upstream.
- **Two upstream tests pass with or without the fix.** "passes class, style and attributes to the svg" and "updates attributes that change after the first render" in `compat-config.test.ts` guard against the switch to MODE 3 breaking attribute passing. They are regression guards for the fix, not tests of the bug. Kept, for the same reason.
- **Our test passes with either half of the fix.** The click on the svg bubbles to the anchor, so commit 1 alone or commit 4 alone satisfies it (the coordinator measured this; I did not rerun it). That is the right behavior for a test of "clicking the icon opens the file browser", so it stays as is.
- **The drop, dragover and dragleave handlers on the same icon have no unit test.** They were lost on `release_26.2` in the same way as the click. John asked for exactly one new test, so none was added; the browser check and `screenshots/workbook_icon_dragover.png` cover them.
- **No E2E test was added.** The Selenium workbook tests (`lib/galaxy_test/selenium/test_workbook_mapping.py`, through `upload_workbook`) set the file on the hidden input and never click the icon. Clicking the icon opens the operating system's file chooser, which Selenium can't drive, and `lib/galaxy/selenium` has no file-chooser support for Playwright either. An E2E test for the click would need that added to the driver wrapper first, which is out of scope for a backport.
- **`mount` instead of the README's preferred `shallowMount`.** All four files use `mount`. `shallowMount` would stub `FontAwesomeIcon`, `GButton` and `HiddenWorkbookUploadInput`, which are the parts the bug lives in, so `mount` is the right choice here.

## Details

### Results

Run from `client/` with node 22.20.0 and `--maxWorkers=2`, machine load between 25 and 77.

On the branch (`f7d2a113764`), all four files in one run: 4 files passed, 7 tests passed, 120.76s.

On `release_26.2` code with the branch's four test files copied in. This ran in a throwaway copy made with `git archive origin/release_26.2` and the worktree's `node_modules`, so the worktree's source files were never reverted and the running Vite server was not disturbed. The copy has been deleted.

| Test | Branch | `release_26.2` |
|---|---|---|
| compat-config: binds listeners to the svg | pass | fail: `expected "vi.fn()" to be called 1 times, but got 0 times` |
| compat-config: passes class, style and attributes to the svg | pass | pass |
| compat-config: updates attributes that change after the first render | pass | pass |
| PairedDatasetCellComponent: swaps the pair from the swap button | pass | fail: `Cannot call trigger on an empty DOMWrapper` |
| PairedDatasetCellComponent: unpairs the pair from the unpair button | pass | fail: `Cannot call trigger on an empty DOMWrapper` |
| ExportLink: copies the export URL when the copy button is clicked | pass | fail: `Cannot call trigger on an empty DOMWrapper` |
| BuildFileSetWizard: opens the file browser when the workbook upload icon in the title is clicked | pass | fail: `expected "click" to be called 1 times, but got 0 times` at `BuildFileSetWizard.test.ts:18` |

The `release_26.2` results came from two runs, because the first copy lacked the `lib/` YAML files that `client/src` links to and two files failed to import. The first run gave the compat-config and PairedDatasetCellComponent rows (255.45s); the second, with those files added, gave the ExportLink and BuildFileSetWizard rows (2 files failed, 2 tests failed, 418.68s).

### `BuildFileSetWizard.test.ts` (commit 5, ours)

- Tests behavior, not implementation: it clicks the element a user clicks (`svg.workbook-upload-helper`) and checks the one effect jsdom/happy-dom can show, a `click()` on the hidden file input, found by the same `data-description` the Selenium tests use.
- The only mock is a spy on that input's `click`, with a no-op body. A real file chooser can't be observed in a unit test, so the spy is the narrowest seam available.
- Fails on unfixed code at its own assertion, not on a missing element or fixture.
- No layout faking, no API calls, no store setup beyond `getLocalVue()`.
- It is not a "Baseline tests" commit and should not be: it fails without the fix.

### Upstream tests (commits 1-4, not editable)

- `compat-config.test.ts` relies on `tests/vitest/setup.ts` importing `@/compat-config`; it does not import the config itself. That is the point of the test (the unit-test setup and the app share one config), though the dependency isn't visible in the file.
- `ExportLink.test.ts` mocks `@/utils/clipboard` with `vi.mock`, which is reasonable: the real `copy` needs `navigator.clipboard`.
- `PairedDatasetCellComponent.test.ts` passes plain `vi.fn()` callbacks in the ag-grid `params.context`, which is how the grid calls the component. No mock to replace.
- The other five converted icons (`CellDiscardComponent`, `FilterObjectStoreLink`, `DatasetSource`, `OrganizationForm`, `PersonForm`) have no component test. The compat-config listener test covers the shared cause for all of them.

### Timing

Under load the ExportLink test took 5014ms on `release_26.2` code and the wizard test 3075ms, against 216ms and 194ms on the branch run. Mounting these components is slow when the machine is saturated, so a 5 second timeout on this machine reflects the load and not the tests.
