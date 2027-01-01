Run via opus at high effort.

# E2E test polish debrief

The workbook test now finds the wizard's hidden file input by a `data-description`, the same one 26.2 and `dev` use, instead of by its place in the page. Head `83f2df9d689`, still 5 commits in the same order.

## Changes

All in the commit "Send SHA checksum columns of the rule builder to the API":

- `HiddenWorkbookUploadInput.vue` takes an optional `dataDescription` and puts it on its `<input>`.
- `BuildFileSetWizard.vue` sets it to `workbook shortcut file input`.
- `workbook_shortcut_file_input` in `navigation.yml` selects that. It was `.wizard-container h2 input[type="file"]`.

The test itself didn't change.

## What was fine already

- **Selectors:** the test has none of its own. Both `file_set_wizard` names, and now both selectors, are the ones on `release_26.2` and `dev`.
- **Waits:** no sleeps. The click on the import button waits until the button is enabled.
- **Shared helpers:** the upload happens once in one test, so it has no helper. 26.2 has `set_file_input` and `upload_workbook`, and a second version here would only conflict with them.

## Screenshots

- `rules_workbook_sha256_column` shows the rule "Set column C as Hash (SHA256)" and two rows. The checksum cells are out of view: at 1280 pixels the grid only has room for part of the URL column.
- `rules_workbook_sha256_column_imported` shows "right checksum" in green and "wrong checksum" in red.

## Checks

- E2E test with a rebuilt client: 1 passed, with Selenium. It ran just before the change was folded into its commit; the code is the same.
- `vue-tsc`, ESLint and prettier pass. The 8 checksum client tests and the 20 Python parser tests pass.

## Merging forward

On 26.2 and `dev`, keep their versions of the two components and of `file_set_wizard`: they already have this attribute, and there the prop is required. The upload line of the test still has to change, as `test_challenges_debrief.md` says.
