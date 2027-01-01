Run via Claude Opus 5.6.

`test_rules_rows_without_identifier` now finds the rule's column through `navigation.yml`, checks that the Upload button is enabled again, and takes four screenshots instead of one.

## Changes

All are in the commit "Refuse rows without an identifier in the rule builder".

- **Selector:** `rule_builder_filter_empty` used a CSS selector. It now uses a new `rule_editor_column_selector` in `navigation.yml`. 26.2 and `dev` have the same entry with the same name, so it merges cleanly.
- **Wait:** after the filter, the test waits until the button is no longer disabled.
- **Screenshots:** message, filter form, filtered table, imported list. The helper takes a `screenshot_name`, like the ones around it.
- **One sleep, with a comment:** the button's color fades in, and nothing in the DOM shows when that ends. Without the sleep, the third screenshot showed an enabled button that looked disabled.

## Left alone

- **The other rule helpers** still use the CSS selector. Later releases changed the same lines, so editing them here risks merge conflicts.
- **The DOM.** The existing classes and `aria-disabled` are enough.

## Result

The test passes under Selenium (1 passed, 66 s). It ran with the client build from before the two Codex review fixes, which are now in the same commit. It needs one more run with a new build.

## Merging forward

Git merges the branch into 26.0, 26.1 and 26.2 without conflicts, but the E2E test needs edits there. I read the code for this and didn't run the test on those releases.

- **26.0 and later:** `select2_set_value` is gone. Use `select_set_value` in `rule_builder_filter_empty`.
- **26.2 and `dev`:** the `upload_rule_*` helpers are gone too. Start the import with `upload_context("rule")`, as the other rule tests do. They submit with `file_set_wizard.wizard_submit_button`, so the checks of the disabled and enabled button must use that button.
- **26.2 and `dev`:** regenerate `client/src/utils/navigation/schema.ts` (`node navigation_to_schema.mjs` in `client/`), because `navigation.yml` has new entries.
