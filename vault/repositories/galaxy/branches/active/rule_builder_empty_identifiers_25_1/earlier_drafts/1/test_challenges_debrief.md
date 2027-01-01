Run via Claude Opus 5.6.

# Test challenges debrief

Only the Jest file changed. No client source, selector or Selenium code did, so the E2E test wasn't rerun.

## Dropped

- **"imports rows that all have identifiers".** The E2E test shows this after it filters the bad row out.
- **"looks at the rows after the rules".** It also passed without the fix. The E2E test covers filtering a short row. What was left, cells with only spaces, has its own test now.

## Rewritten

- **The mock of `Upload/utils`** is replaced by the shared API mock, `useServerMock`.
- **"accepts a corrected rule"** called the component's methods and set its data. It now clicks the edit icon, ticks the box and clicks Apply.
- **"saves the rules of the Apply Rules tool"** only looked at the button. It now clicks it and checks the saved rules.
- **"names the rows without an identifier"** also has a paired indicator column, which no test covered.
- **"only reports the rule if a rule failed"** also checks that the button is disabled.

## Added

- **"filters out identifiers that are only spaces"** checks the table after the On Emptiness filter.
- **"explains on Create that a mapped column doesn't exist"** is a baseline test. The implementation review found that the new check could hide this error.

## Kept as they are

- **The helpers in `emptyCells.ts` have no tests of their own.** The tests of the form cover them, and can fail at their own assertions without the fix. Tests of the helpers would only fail because the file is missing.
- **The E2E test** uses the existing helpers. It needs its own selector for the disabled button: `GButton` sets `aria-disabled`, which `assert_disabled()` doesn't see.
- **No E2E test for a failed rule.** The Jest test now goes through the same controls.

## Checks

| Code | Result |
| --- | --- |
| Base | the 2 baseline tests pass, the other 7 fail at their own assertions |
| Second commit | its 2 tests and the baseline tests pass, the other 5 fail at their own assertions |
| Third commit | all 9 pass |

Each commit's own version of the file passes, and ESLint and Prettier are clean. Three parts of the fix were also taken out one at a time: the check for missing columns, the replacing of an edited rule and the emptying of cells with only spaces. Each time exactly one test failed, the one meant for it.

By reading only: without the fix, the E2E test would fail at its first assertion, the message.

The commits were rewritten, so the hashes differ from those in the implementation snapshot. HEAD is `838cb05c95a`. Nothing is pushed.
