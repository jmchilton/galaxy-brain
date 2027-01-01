Run via Opus 5.6 at inherited effort.

# Test challenges debrief, third round

Commits on top of `63151515a8d`: `f0d7eabb28e` fixes a gap in it, which a more realistic test found. `a53d552a6cc` and `cde60edca14` only change tests.

## The newest commit: rows that lack a link

- **Found and fixed: a workbook's link with only spaces still wasn't noticed.** Spaces were only removed from data pasted without a header. Rows of an uploaded workbook, or of data pasted with a header, take another path. So the review's finding 2 was only half fixed: the sheet sent the link `" "`. Links of these rows are now trimmed too. Their identifiers aren't, as other columns of the workbook can refer to them by the exact text.
- **Added:** a test with the rows of a parsed workbook, one without a second link and one with a space. Before, only pasted rows were tested, though the commit is mostly about workbooks.
- **Kept:** "names the rows that lack a link…". A browser test would only add the look of a message that disappears after 3 seconds, as nothing is sent to Galaxy.

## Other tests

| Test | Change |
|---|---|
| BuildFileSetWizard: can't go back while the rule builder imports | Reaches the rules by clicking through the wizard, not by calling its internal `wizard.goTo`. |
| RuleCollectionBuilder: can't check the import (408, 502, 522) | One case (522) instead of three. Which codes may pass is tested in `simple-error.test.ts`, and 502 in SampleSheetWizard. |
| SampleSheetWizard: doesn't ask for the job if the form is gone | **It passed without the branch's code too.** The old code asked three seconds later, and the test didn't wait. Now it does. |
| `isRetryableApiError` | Unchanged. Small and direct, and the stores use the function too. |

The remaining tests of the branch were read again and stay as they are, for the reasons in the earlier rounds ([first](earlier_drafts/1/test_challenges_debrief.md), [second](earlier_drafts/2/test_challenges_debrief.md)).

## Results

- **Vitest:** the four changed files pass (54 tests).
- **Lint and types:** eslint has no errors. `vue-tsc` has none either.
- **Without the code they test**, in a copy that has been deleted:
  - Both tests of missing links fail with the sheet as it was before `63151515a8d`. The workbook test also fails with that commit, at its message.
  - The wizard, rule builder and form-is-gone tests fail, each at its own assertion.
  - Of the `isRetryableApiError` cases, 408 and 522 fail. The other five pass, as they describe what was there before.

## Not checked

- No browser or API tests were run, as none changed. The sheet's code did change a little, so the sample sheet tests in the final run matter.
- The case where a row has neither a link nor an identifier, and is named by its number, still has no test. It takes a pasted row that only has text in a later column.
- That Galaxy refuses a link with spaces was read, not run.
