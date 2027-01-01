Run via Claude Opus 5.6.

# Test challenges debrief

This is the third challenge, after the second, small expansion. It covers only the tests for rules that can't be applied and `emptyCells.test.ts`. The [first](earlier_drafts/1/test_challenges_debrief.md) and [second](earlier_drafts/2/test_challenges_debrief.md) cover the rest. No bug was found, and no production code changed.

## Rules that can't be applied

- **`applyRules.test.js` is gone.** Galaxy already has a shared list of cases for these rules, `lib/galaxy/util/rules_dsl_spec.yml`, which both the Python and the JavaScript code are tested with.
- **Three cases in that list** now say that a rule fails if its column doesn't exist: one for rules with one column, and one for each column of rules with two. The Python code already did this.
- **The JavaScript test of that list, `RuleDefinitions.test.ts`, now checks errors.** Before, a case that should fail passed whatever happened. This also makes the older case of an expression without a match a real test.
- **The test for a rule that throws** moved to `RuleDefinitions.test.ts`.
- **Dropped:** the test that rules can use columns of earlier rules when there are no rows. The test in `Form/utilities.test.js` fails for the same mistake.
- **Kept:** the form test that removes a rule another one needs. It's the case a person meets, and the only test that the form doesn't freeze.

## `emptyCells.test.ts`

All six tests stay. Four of them are the only ones to notice some mistake. The other two, "names the rows" and the one for a column that is empty in every row, overlap with form tests, but only they check the whole message with its advice.

- The check that filled columns give no message is gone, form tests have it.
- The test about incomplete pairs has a clearer name. The form tests cover a missing link, this one a missing identifier.

## Not tested

- **No new E2E test.** The error shows beside the rule like any other, and the form test covers that.
- **Without rows, a rule that uses a *removed* column isn't noticed,** for example in the tool form of Apply Rules. `removeColumns` compares text with numbers, so it never removes a column from the list. This is old, and from reading the code only. The check can only be too lenient because of it, never too strict.

## Checks

- Each commit passes with its own tests: 62, 62, 65, 70, 70, 82 and 86, in four test files. The Python test of the shared list passes too.
- On the code before their commit, the five new tests about rules fail.
- Thirteen parts of the code were broken one at a time. Each time at least one test failed.
- ESLint and Prettier are clean. `vue-tsc` wasn't run on the changed TypeScript tests.

The challenge ended at `45df45395cb`. After it, the gap with removed columns was closed and short rows got their own commit, see the [review of the expansion](subagents/rescope_review_2.md).
