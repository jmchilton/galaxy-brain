# Test challenges debrief

Run via Opus 5.6 (claude-opus-5-6) at high effort.

All the tests stay. One missing check was added to the narrow window test, one unit test was made stricter, and every narrow window check that can run on the unmodified `release_26.0` client was seen failing there.

## Changed

- **Options under the table** now also have to lie inside the wizard step. See the next section.
- **"Goes past skipped steps in both directions"** (vitest) skipped every step in between, so a Back button that always went to the first step would have passed. It now walks a, c, d, c, a with only b skipped. It passes on the `release_26.0` component.
- **`source_cards`** in `navigation.yml` uses the cards' existing `data-import-source-from` attribute, not a class this branch adds. Without the fix the check now fails on the layout, not on a missing element.

## `_assert_contents_fit` or `_assert_inside_step` for the options?

Both. Each misses a layout the other catches. Measured in Galaxy at 800 px, with the step from 163 to 426:

| Layout forced on the options | Contents fit | Inside the step |
| --- | --- | --- |
| As on the branch | pass | pass |
| Equal thirds, as before the branch: the menus overlap | **fail** | pass |
| Each 300 px wide, 144 to 444 | pass | **fail** |
| Collection name 400 px wide, 94 to 494 | pass | **fail** |
| No wrapping | **fail** | **fail** |

## Do the tests fail without the fix?

The table shows each check at 800 px on the `release_26.0` client, run separately so one failure didn't hide the next.

| Check | Without the fix |
| --- | --- |
| Numbered steps inside the step | fails: they run to 572 |
| Source cards | fails: 84 to 505 |
| Workbook cards at least 160 px wide | fails: 52 px |
| Paste box inside the step | fails: 13.5 to 575.5 |
| Sample name fits | fails: 106 px of text in 52 px |
| Options | can't run: `.sheet-option` is new. The table above forces the old layout instead. |

- **Baseline browser test:** `test_pasted_sheet_layout` passes on the `release_26.0` client (Playwright).
- **Baseline unit tests:** all 5 pass on the `release_26.0` component.

## Challenged and kept

- **Wizard navigation unit tests.** They use no mocks and no layout, and check what the user sees. A browser test would need a real wizard for each mix of skipped and invalid steps. Four of five deliberate breaks in `GenericWizard.vue` were caught: Back going to the first step, skipped steps shown, jumping past invalid steps, and no submit. The fifth, removing the validity check in `goNext`, changes nothing, because the button is already disabled.
- **`mount`, not `shallowMount`,** in those tests: the steps are inside BootstrapVue cards, which `shallowMount` would stub.
- **`test_set_window_size`.** It sits in the existing driver test file. If the resize did nothing, the narrow test would pass at 1280 px.

## Results

- vitest, `Common/Wizard`: 5 passed.
- `test_set_window_size`: 3 passed (Selenium, Playwright, proxy).
- `test_sample_sheet_wizard.py`, after all changes: 2 passed on Playwright, 2 passed on Selenium.
- black, isort, ruff, mypy, prettier and eslint are clean on the changed files.
