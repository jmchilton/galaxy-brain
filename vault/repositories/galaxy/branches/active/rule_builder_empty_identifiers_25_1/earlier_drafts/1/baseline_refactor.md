Run via Claude Opus 5.6.

# Baseline refactoring

Three commits now come before the fix: one pure refactoring, and two that change behavior a little. The final tree is the same as before (`c219d927220`).

| Commit | | Jest |
| --- | --- | --- |
| `61168c5dd58` | Baseline tests for the rule builder's Create button (unchanged) | 64 pass |
| `d809a86a891` | List the rule builder's link columns in one place | 64 pass |
| `7dd67e93ede` | Keep the errors of rules out of the rules | 67 pass |
| `7d0ca6cb287` | Report mapped columns that don't exist at once | 67 pass |
| `5d96bdef36e` | Refuse rows without an identifier in the rule builder | 74 pass |

## The commits before the fix

- **Link columns: no change in behavior.** `linkMappings` replaces the same three lookups in two checks. The tests only cover input that passes these checks, not input they refuse. I compared that by reading.
- **Errors of rules: changes behavior.** `applyRules` returns `ruleStatuses`, and the rule builder, the rule previews and the tool form read it. This replaces the earlier commit "Disable the rule builder's Create button when a rule fails".
  - A failed rule disables **Create** at once.
  - Errors are no longer saved with the rules, and an error saved earlier no longer blocks the tool form.
  - An edited rule is applied again if the edit adds an option. This has to be in the same commit: without it, **Create** would stay disabled after such a correction.
- **Mapped columns: changes behavior.** The message appears in the form and **Create** is disabled. Before, an error page came after the click. This also applies to Apply Rules.

"The form is valid when it has no messages" is in the mapped columns commit, not in the pure refactoring. On the base code the result of `validRules` depends on when it is first read, so this change is only safe once the errors are out of the rules.

The fix keeps the empty cell helpers, filling up short rows, the early `validInput` event for the wizard, and the E2E test.

## Tests changed on the way

- The Apply Rules baseline test compares strictly from `7dd67e93ede` on, which shows that no error or warning is saved.
- The test for a mapped column that doesn't exist expects the message in the form from `7d0ca6cb287` on. The fix only renames it.

## Checks

At each commit: Jest for `RuleCollectionBuilder`, `RuleBuilder/`, `Form/utilities` and `RuleDefinitions`, and ESLint and prettier on the changed client files. Not run: `vue-tsc` and the E2E test. `RuleDisplayPreview` and `RulesDisplay` have no Jest tests.
