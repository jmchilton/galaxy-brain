Run via Claude Fable 5.2.

**Recommendation: expand, by one test.** Add one integration test that defers a remote file and checks it ends `deferred`; keep everything else as implemented. This round made `RemoteFilesContext` read its rows' Deferred checkboxes to decide what state to wait for, and no committed test reaches that code: no remote-file test calls `start_and_wait_for_uploaded_hids()` at all. The test is about twelve lines in an existing class, needs no new selector or helper, and a temporary version already passed. Every other candidate is rejected for this branch and listed as a follow-up or as an observation for John. With the test the branch is about 435 added and 104 removed lines in 20 commits, which is a reasonable size for one PR.

If a second expansion is not wanted, the branch is sound as implemented. The cost is that the `UrlUploadContext` fix for remote files ships untested.

# Scope evaluation: selenium_upload_history_tests (second round)

## Recommended addition

One commit, "Test deferring a file from a remote file source", after "Test uploading from a remote file source with row metadata":

- **`test/integration_selenium/test_upload_activity_remote_files.py::test_upload_from_remote_file_source_deferred`.** Stage `a` from the Posix source with `{"deferred": True}`, assert `start_and_wait_for_uploaded_hids() == [1]`, then assert over the API that the dataset's state is `deferred`. Use the row option, not the header toggle: `test_paste_links_toggle_all_deferred` already covers the header.

Nothing else changes. No client file, selector or helper is touched.

## Possible Decompositions

As implemented the branch is 421 added and 104 removed lines over 18 files in 19 commits: eight infrastructure commits (167 added, 107 removed) and eleven tests. No split is recommended here.

The commits, with what each test needs:

| | Commit | Needs |
|---|---|---|
| R1 | Apply upload metadata in one place, on the upload item | |
| R2 | Select upload row options by a row test id, not table position | R1 |
| R3 | Find the local file input through its navigation target | |
| R4 | Give remote file upload rows the row test ids of the other upload methods | R2 |
| R5 | Add test ids and a helper for the upload table's toggle-all checkboxes | R2 |
| R6 | Open the Histories activity through one navigation helper | |
| R7 | Share the upload screenshot helper through UsesUploadActivity | |
| R8 | Wait for an upload row's datatype and genome selects to be enabled | R2 (same lines of `navigation.yml`) |
| T1 | Test that an inactive user's upload fails with the activation error | nothing (integration) |
| T2 | Test pasting content with Spaces→Tabs from the Upload panel | R1, R2, R7 |
| T3 | Test uploading several local files picked in one selection | R3, R7 |
| T4 | Test archiving the current history from History options | R6 |
| T5 | Test pasting content with POSIX line conversion turned off | R2, R7 |
| T6 | Test uploading a gzipped file with Auto-decompress turned off | R2, R7 |
| T7 | Test Spaces→Tabs on one of several pasted links | R1, R2, T2's setter |
| T8 | Test deferring every pasted link from the upload table header | R5, R7 |
| T9 | Test uploading from a remote file source with row metadata | R4, R7, R8, T2's setter (integration) |
| T10 | Test unarchiving a history from Archived Histories | T4 |
| T11 | Test that an archived history set as current shows the archived notice | T4 |

The recommended deferred remote test would sit after T9 and needs R4.

**Option A: one PR.** All 19 commits in the current order.

**Option B: infrastructure, then tests.** PR 1 is R1 to R8. PR 2 is T1 to T11. PR 1 changes helpers that existing tests already use, so it is covered on its own, but R4's and R5's test ids and `toggle_all_option` have no caller until PR 2.

**Option C: by area, two PRs.** Upload: R1 to R5, R7, R8 and T1 to T3, T5 to T9 (15 commits, 15 files). History archiving: R6, T4, T10, T11 (4 commits; `navigates_galaxy.py`, `navigation.yml`, `HistoryMessages.vue` and the new test file). The two share no code and can land in either order; they touch different parts of `navigation.yml` and `navigates_galaxy.py`.

**Option D: three PRs.** Option C with the upload PR cut in two. First, the changes to existing helper behavior with no new surface: R1, R2, R3, R7, R8, which existing upload tests cover. Second, on top of it, the upload options work: R4, R5 and the eight upload tests. Third, independent of both, the archive PR of option C.

**Option E: by test suite.** The integration tests run in a different CI job from the framework tests. PR 1: T1 alone, which needs none of the infrastructure commits. PR 2: everything else. Or move the remote-file pieces (R4, T9 and the recommended deferred test) to the integration side too, in which case that PR needs R1, R2 and R8 first.

**Option F: by origin.** PR 1 is the original extraction: R1, R2, R3, R7 with T1 to T4. PR 2 is the expansion: R4, R5, R6, R8 with T5 to T11; T4 would open the Histories activity inline until R6 lands. The alt branch `selenium_upload_history_tests_alt_original_scope` is close to PR 1 but is the first hardened draft, so it lacks this round's changes to those commits.

Ordering inside any PR: R1 before R2; R2 before R4, R5 and R8; each test after the commits in its "Needs" column; T4 before T10 and T11.

## Scopes considered

### As implemented

Eleven E2E tests over the upload panel (row options, header toggle-all, several files in one selection, remote-file row metadata, an inactive user's upload) and history archiving (archive, unarchive, the archived notice), on eight test-infrastructure commits.

| Pros | Cons |
|---|---|
| <ul><li>Every `UploadRowOption` has a setter and a test; archiving is followed through to Unarchive.</li><li>All eleven pass under Playwright; each was shown to fail when its behavior is broken.</li><li>No product change beyond test ids and one `data-description`.</li><li>Already a reviewable size.</li></ul> | <ul><li>`RemoteFilesContext`'s row-reading `_staged_dataset_states`, added this round, has no committed caller.</li><li>The Selenium backend has not run locally (no chromedriver); CI is the first run of the multi-file `send_keys` path.</li></ul> |

### Recommended: as implemented plus the deferred remote file test

The one test above.

| Pros | Cons |
|---|---|
| <ul><li>Gives the one piece of uncalled helper code on the branch a caller, and pins the Codex P1 fix.</li><li>First E2E test of Deferred on a file source; the first evaluation left it out only because the behavior was unconfirmed, and the temporary test confirmed it.</li><li>About twelve lines, one file, no new infrastructure.</li></ul> | <ul><li>A second re-scope, so one more integration run and review pass.</li><li>One more test in a class that needs its own Galaxy on this host.</li></ul> |

### Larger: also the export archive variant, inline context scoping, stable row handles or a helpers file split

Adds any of candidates 2, 4b, 5 and 6 below.

| Pros | Cons |
|---|---|
| <ul><li>Covers the second tab of the archive wizard.</li><li>Closes the two Codex P2 findings on the helpers.</li></ul> | <ul><li>The export test needs Celery tasks, a writable file source, a UI or API export first and new selectors in `HistoryArchiveExportSelector.vue`; it is a PR of its own size.</li><li>Inline scoping is a redesign of the workflow run form's upload context, which is the next group's code.</li><li>Stable row handles need a row identity in four Vue tables, and no test here needs them.</li><li>A file split moves about 1100 lines and would bury the branch's real changes in review.</li></ul> |

### Contract

Drop the archive tests or the second-round infrastructure commits (R7, R8).

| Pros | Cons |
|---|---|
| <ul><li>Smaller PR.</li></ul> | <ul><li>Nothing on the branch is unused or off-topic; R8 fixes a race the remote metadata test can hit, and R7 is used by seven tests.</li><li>Splitting archive out is a decomposition (option C), not a scope cut.</li></ul> |

## Details

<details>
<summary>Each candidate from this round</summary>

**1. Deferred remote file test. Recommend.** `start_and_wait_for_uploaded_hids` is called only from `lib/galaxy_test/selenium/` tests, never through a remote-files context: the three remote-file test files (`test_upload_activity_remote_files.py`, `test_upload_ftp.py`, `test_upload_file_sources.py`) all call `start()` and wait on the history panel themselves. So `RemoteFilesContext(UrlUploadContext)` is the only helper code on the branch that no committed test runs, in either its `ok` or `deferred` branch. The first evaluation rejected "a second deferred-row test" for paste links because dev had one; this is a different upload method and a different helper path, and it held Deferred out of the remote metadata test only because the behavior on a `gxfiles://` source was unconfirmed. The temporary test in the quality review confirmed it.

**2. "Free storage space" archive variant. Reject; follow-up.** `HistoryArchiveWizard.vue` shows the export tab only when `enable_celery_tasks` is set and the user has a writable file source. A UI test has to make an export record first, wait for the task, pick the record in `HistoryArchiveExportSelector`, confirm the purge and check the result, with new selectors for the selector and its record cards. The API side is covered by `test/integration/test_history_archiving.py`. This is a new integration test class with its own setup, not a cheap addition to this branch.

**3. `testId` on `UploadOptionDefinition`. Reject; a reviewer's call.** Both spellings are defensible. `uploadOptionTestIds.ts` is typed `Record<UploadOptionKey, string>`, so it cannot miss an option, and it sits beside its only two consumers. Before the branch, the cell component held these ids itself in an if-chain; the branch kept them at the component layer and made them complete. Moving the stems into `composables/upload/uploadOptionModel.ts` puts a test hook in the product's option model for no test gain. It is a ten-line change if a reviewer asks.

**4a. A wait at the end of `set_advanced_mode`. Reject.** The helper is base code, and the only wait that means anything is for an advanced-only control. The click sets the input's checked state at once, so waiting on that proves nothing about the table re-rendering. Both tests that use advanced mode then set an advanced-only row option, and `_set_option` waits for that checkbox to be present. No flake has been seen.

**4b. Splitting `upload_activity_helpers.py`. Reject; follow-up PR.** The file was 1094 lines at the base and is 1164 now. A split is a pure move of base code that no test here needs, and inside this PR it would hide the branch's 180 changed lines of that file among about 1100 moved ones. It is better as its own PR after this one lands.

**5. Scoping `UploadMethodInlineContext`. Confirm the rejection.** Nothing changed since the first evaluation: the paste textarea and every row target are page-wide in that context, not only the new option targets, so it is a redesign. Its only tests are in `test_workflow_run.py`, and the workflow tests are the standing branch's next group, due to start once this branch hardens. Hand it to that group as a finding. No test on this branch uses the inline context.

**6. Row handles that survive a re-sort. Reject; follow-up.** Handles index rows by staging order in every staging helper on dev. A handle that follows its row needs a per-row identity in the DOM (four Vue tables) and a rewrite of how `UploadItem` addresses rows. No test on the branch sorts and then stages. The one place that must be right after a sort, the expected end state per row, already reads the rows at start time.

**7. Product observations. List, don't fix.** See the next section.

</details>

<details>
<summary>Observations for John (not fixed)</summary>

Product:
- **Duplicate `restore` action id.** `client/src/components/History/useHistoryCardActions.ts` gives Restore (deleted history) and Unarchive (archived view) the id `restore`, so both render as `g-card-action-restore-history-<id>`. A subagent saw only one button on a deleted, archived history in the Archived tab, so the branch's `unarchive` target is not ambiguous there.
- **Staged upload table wider than its panel at 1280px.** Clicking a row option scrolls the table sideways, hiding the name column. A user at that width has to scroll to reach the options.
- **Header "Auto-decompress" label truncated in advanced mode** ("Auto-decompre"); the row label is not.
- **Inline workflow upload panels each render `id="local-file-input"`**, so the id repeats when several are mounted (from the first round).

Test helpers:
- **`set_dbkey` does nothing for an unknown build.** `select_set_value` types the value and presses Enter when no option matches exactly, and never checks what was picked. This is how the remote metadata test first "passed" its setter on a Galaxy with only `?`. The fix belongs in `select_set_value`, which the whole suite uses.
- **Removed `paste_links_row_deferred_checkbox` / `_label` targets.** They exist on `release_26.1` and `release_26.2`, and the stock `core.deferred` tour on `release_26.2` uses one. On this branch the tour is updated in the same commit. An out-of-tree tour using the old names would fail to load on dev, and a backport of this branch would need the tour change with it.

</details>

<details>
<summary>Follow-ups and remaining validation</summary>

Follow-ups, none for this branch:
- UI test of archiving with an export record (candidate 2).
- Scope the inline upload context's selectors, with the workflow tests group (candidate 5).
- Stable staged-row handles (candidate 6).
- Split `upload_activity_helpers.py` (candidate 4b).
- Make `select_set_value` fail when the value isn't an option.
- `UploadItem.remove()` has no caller in any test on dev or here; the branch gave remote rows the remove test id for parity only.

Still to validate: the Selenium backend, which this host cannot run. CI will be the first run of `set_file_input` with a list (`send_keys` of newline-joined paths) and of `is_selected` on the header checkbox.

Group boundaries: every test and the recommended addition are in the upload panel or history archiving. Nothing is taken from the workflow, interactive tool, tool form or Activity Bar, masthead and flatten groups.

The branch record's `index.md` Scope section still describes four tests.

</details>
