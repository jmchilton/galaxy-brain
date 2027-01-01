Run via Opus 5.6 at inherited effort.

# Baseline refactor

One refactoring of the client and one of the browser tests now come before the fix: the import forms follow an import as one state instead of eight separate values. The branch went from eleven commits that corrected each other to eight, with the same final code.

The state before is kept in the local branch `fetch_import_failures_26_2_before_baseline` (`7b5b712a15e`). When this step ended, `git diff` between the two was empty.

## The series

| Commit | What |
|---|---|
| `4c6d3bc58b7` | **Baseline tests** for imports in the import forms and the fetch API |
| `e05f0758293` | **Refactoring:** tidy the browser tests of the data landing and the sample sheet form |
| `3f1f8cf1a88` | **Refactoring:** follow an import as one state in the import forms |
| `ae929e2529f` | Leave a required input empty after its import fails (from the older review branch) |
| `50b21228d46` | Keep the sample sheet wizard when a history refresh fails (from the older review branch) |
| `a38e842ab7c` | Document that a fetch job is ok even if a download failed |
| `d4860590553` | Report data that failed to import in the import forms (data landing, sample sheet) |
| `907881ed793` | Report data that failed to import in the rule builder too |

## The refactorings

- **One state** (`composables/fetch.ts`, `FetchLanding.vue`, `SampleSheetWizard.vue`): `useFetchJobMonitor` has a single `fetchState`, and one poll replaces `useJobWatcher`. The texts and the behaviour of the base are kept, such as the doubled "Error importing data" and a grid that disappears while importing. The fix changes those. The one difference, which users don't see, is that polling stops once the form is gone. Two unit tests cover that.
- **Browser tests:** shared helpers, selector names that `ag_grid_edit_cell` can use, and no sleep.

## Choices

- **The rule builder isn't a refactoring here.** Its own polling gave up at the first failed status request, and the shared code tries again. Moving it first would have changed what users see, or needed code only to imitate the old behaviour. It is now a commit of its own after the fix.
- **The two older commits come before the fix,** as they stand on their own and the fix's browser test of a required input needs the first. They keep their author, date and subject. The second has the later version of its test, and a reason in its message, which it lacked.
- **Only tests that pass on the base are in the baseline commit.** All final tests of the three forms were tried on the base first. Ten of 33 failed there and came with the commits that make them pass.

## What ran where

| Commit | Vitest | `vue-tsc` | Other |
|---|---|---|---|
| `4c6d3bc58b7` | 23 passed (the three form tests) | no errors | API test `test_fetch_reports_failed_downloads_on_items` passes |
| `e05f0758293` | not run, no client code changed | not run | Playwright: 5 passed (both data landing tests, the sample sheet test and the two ChIP-seq tests), with the base's client |
| `3f1f8cf1a88` | 34 passed (landing folder, rule builder, sample sheet wizard) | no errors | |
| `50b21228d46` | 104 passed (FormData, CollectionCreatorIndex, SampleSheetWizard) | not run | |
| `a38e842ab7c` | not run | not run | description and generated schema only |
| `d4860590553` | 816 passed (all related folders) | no errors | |
| `907881ed793` | 818 passed (the same folders) | not run again | not run again; superseded by the larger scope |

eslint has no errors at the commits with client code, and ruff and black none at the end.

## Not checked

- `ae929e2529f` was only tested together with the commit after it.
- The browser tests weren't run at `3f1f8cf1a88` or `d4860590553`.
- Selenium wasn't run, only Playwright. mypy wasn't run.
- The API schema wasn't generated again.

## After this step

The agent that did this stalled before its last checks. The implementing agent compared the two trees again, read the commits, and confirmed the 818 unit tests in the log. It also removed two unused parameters in `SampleSheetWizard.test.ts`, left over from a dropped test, so the last two commits have new ids (the ones above) and that file differs from the backup branch in three lines.
