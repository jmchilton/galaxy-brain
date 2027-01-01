# Implementation debrief

**STATUS: READY.** Base `release_26.2` (`520a322803f`), head `188ff10e03a`, 14 commits. Polishing then added three commits, see the [polish debrief](polish_debrief.md). No PR, and the [prepared issue](../../../issues_incubator/incubating/fetch_failed_download_reported_as_success/index.md) isn't filed.

The sample sheet form, Rule-based Data Import and the data landing page no longer report success when a download failed. They name each item that failed and why, and keep what was typed so that people can try again. Broken or missing links can be corrected in the sheet. The fetch job still ends `ok`, and the API description tells clients what else to check.

## Choices

- **Partly failed imports** get their own message, which lists what failed and says that the rest is in the history. The data landing page doesn't offer the same import again then, as that would duplicate the good data. It also doesn't if Galaxy refuses to say what became of the import.
- **Following the history, not each item:** once the job is done, one request for failed datasets, one for collections, or both, limited to what was added since the import. Only after a failure with folders or archives are there more. Checking an import of 10,000 datasets took 0.09 to 0.4 s on PostgreSQL.
- **Items that Galaxy doesn't link to the job** (in folders, archives and unnamed collections) count if the request can lead to them. Two such imports at the same time can therefore show each other's failures. Otherwise failures would be missed.
- **The grid stays in the page while importing,** so what was typed is still there after a failure.
- **Retries reach further than the import forms:** the client now also retries after 408 and every 5xx code in the stores for histories, jobs, datasets and collections, at most three times as before. The PR text should say so.
- **Two commits come from an unposted review branch for #25258:** a required input stays empty after its import failed, and the wizard survives a failed history refresh. No commits were taken from `dev`.

## Scope

| Evaluation | Result | Version before it |
|---|---|---|
| [First](earlier_drafts/1/scope_evaluation.md) | Expanded: [links in the sheet can be edited](implementation_rescope_debrief.md) | [original scope](alts/original_scope.md) |
| [Second](earlier_drafts/2/scope_evaluation.md) | Expanded: [rows that lack a link are named](implementation_rescope_debrief_2.md) | [first expansion](alts/expansion_1.md) |
| [Third](scope_evaluation.md) | Keep as implemented | |

## For John to decide

1. **Samples can disappear from a sample sheet without a message.** If rows have the same identifier or none, later rows replace earlier ones, and the form still says "successfully created!". Galaxy's automatic names cause it for links that end in the same file name. I suggest its own issue and a branch from `release_25.1`. See the [evaluation](scope_evaluation.md#expand-refuse-rows-with-a-missing-or-repeated-identifier).
2. **The reverse file of a paired sheet gets the forward file's checksum** if the spreadsheet has a column for each. Also on `dev`. It should be fixed before or with `collection_bad_checksum_25_1`.
3. **Edited collections on the data landing page are refused on 26.2.** #25489 fixed it on `dev`. Should its landing part be backported? Until then, a broken link in a collection can't be corrected on that page.
4. **Should the landing page offer the failed items again** after a partial failure?
5. **One PR or several?** The cleanest cut is three: small fixes, the issue itself, and the corrections in the sheet.

## Merging forward

- **`dev`** conflicts in 9 files, where Bootstrap components, `FormData` and the rule builder's grid were changed.
- **With `collection_bad_checksum_25_1`,** one line of the API description becomes wrong, and nothing conflicts to show it. In `FETCH_DESCRIPTION` in `lib/galaxy/webapps/galaxy/api/tools.py`, delete the list item "an archive of separate datasets that could not be downloaded adds no datasets". Then generate the API schema again. That branch adds a red dataset with the reason instead, which the forms here should pick up like other unlinked datasets (read, not run).
- **`issue_25617_sample_sheet_narrow_26_0`** conflicts with `release_26.2` itself, also in the two grids changed here.

## Checks

| Check | Result |
|---|---|
| Playwright, 11 tests: the three forms, and two that share changed code | 11 passed. The rule builder's test ran again after its last change and passed |
| Selenium, the same 11 | 10 passed. The rule builder's test failed, as Selenium types a tab as a key press. It passes since it pastes its data with spaces |
| API test of what the forms rely on | Passed, but without the strict check that CI uses, so it missed the failure below |
| Vitest | The files next to each change pass: 400 and 292 tests for the two main commits |
| `vue-tsc`, eslint, prettier, ruff, black | No errors |
| mypy, as CI runs it | One error, in `notification.py`, which the branch doesn't touch |
| API tests with CI's strict check before each flush, on the last commit | The test that failed in CI passes, and so do the 34 fetch, URL and error tests in `test_tools_upload.py` |
| Unit tests of dataset discovery, on the last commit | 8 passed. The new assertion fails without the fix |
| Fork CI | See [below](#fork-ci) |

The picture check led to small changes in `FetchFailures.vue` (bullets) and the rule builder (wording) after the complete Playwright run. The complete Selenium run had them. The local test HTTP server isn't used by Galaxy's tests when they run against an external Galaxy, so the sample sheet tests ran with a small plugin from outside the repository that turns it on.

The browser tests, Vitest and `vue-tsc` ran on `7011868b287`. The one commit since then changes only Python code on the server and a unit test.

## Fork CI

CI started again for `188ff10e03a` on 2027-01-01 and is pending. On the head before it, `7011868b287`, 18 workflows passed, 2 were skipped, 2 failed and docs, integration, integration Selenium and Playwright had no result when the new push replaced them.

- **API tests: caused by this branch, fixed.** Only the branch's new test failed, `test_fetch_reports_failed_downloads_on_items`, on this branch and on both alternative branches. The last three completed runs on `release_26.2` passed, including the one on this branch's base. It failed here too once CI's setting `GALAXY_TEST_RAISE_EXCEPTION_ON_HISTORYLESS_HDA` was on. With it, Galaxy refuses datasets in the error state without a size. A failed download in a folder left such a dataset, so the job stayed `running`. Without the setting, as on normal servers, the job finishes.
- **The fix** is the last commit: `persist_hdas` gives a failed dataset without a file a size of 0. This is the branch's only change to server behavior. It is a commit of its own because the branch was already pushed and its history isn't rewritten. It belongs before the baseline tests (commit 1), where it can move if the branch is rebased later. The two alternative branches don't have it.
- **macOS startup: not caused by this branch.** Both startup jobs were cancelled with "The job was not acquired by Runner of type hosted even after multiple attempts", so no step ran. The same happened on the unrelated branch `selenium_activity_bar_tests`. Startup passed on `release_26.2`, and on this branch's first expansion, which has nearly the same code.

## Not covered

- An archive of separate datasets that can't be downloaded still counts as a success here. That needs the server change in `collection_bad_checksum_25_1`.
- The warning for a sheet without a collection name has no test, nor does a row without links and identifier.

## Reviews of the last round

[Second expansion](subagents/normal_review_rescope_2.md), [test challenges](test_challenges_debrief.md), [browser tests](polish_e2e_tests_debrief.md), [performance](performance_challenges_debrief.md), [Codex](codex_review.md), [strict quality review](thermo_nuclear_review.md), [baseline refactor](baseline_refactor.md), [screenshots](screenshot_debrief.md). The earlier rounds are in `earlier_drafts/1/` and `earlier_drafts/2/`. The reviews name commits from before the last clean-up; the baseline refactor maps them to the final ones.

## Snapshot

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/fetch_import_failures_26_2/differential-review/snapshots/20270101T122128Z-hardening-7011868b2873.json
  hardening @ 7011868b2873 vs origin/release_26.2 (merge-base 520a322803ff)
  since 20270101T105246Z-implementation-8de49fc9cb51:
    commits: 2 same, 6 rebased, 4 changed, 1 new, 1 dropped
    hunks:   79 carried, 17 changed, 2 new, 0 dropped
    changed 71e21acac49b Follow an import as one state in the import forms (1 differing hunk)
    changed ba0983b6d9b2 Import values whose cell is still open in the import forms (1 differing hunk)
    changed 32bd039acf81 Report data that failed to import in the import forms (9 differing hunks)
    changed 3d59c703a46c Report data that failed to import in the rule builder too (7 differing hunks)
    new     7011868b2873 Name the sample sheet rows that lack a link
```

After the fix for CI:

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/fetch_import_failures_26_2/differential-review/snapshots/20270101T150201Z-hardening-188ff10e03aa.json
  hardening @ 188ff10e03aa vs origin/release_26.2 (merge-base 520a322803ff)
  since 20270101T122128Z-hardening-7011868b2873:
    commits: 13 same, 0 rebased, 0 changed, 1 new, 0 dropped
    hunks:   98 carried, 0 changed, 2 new, 0 dropped
    new     188ff10e03aa Give a failed dataset that has no file a size of 0
```
