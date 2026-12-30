Run via Claude Fable 5.2.

**Recommendation: keep as implemented.** The branch's scope is coherent and nothing needs to be added or removed before review. Every helper, navigation target and test id the branch adds is exercised by a committed test, with one exception: the `upload-row-N-remove` test id on remote-file rows, a one-line attribute added for parity with the other three upload methods. Its helper, `UploadItem.remove()`, is base code that no test on `dev` calls either. That is not worth a third re-scope. Every candidate the second evaluation deferred is still a follow-up, and none blocks this branch.

# Scope evaluation: selenium_upload_history_tests (third round)

The branch is 438 added and 104 removed lines over 18 files in 20 commits on `dev` (`bdcf3575aba`): eight refactor and test-infrastructure commits, then twelve E2E tests, one per commit. The [first evaluation](earlier_drafts/1/scope_evaluation.md) recommended eleven additions and the [second](earlier_drafts/2/scope_evaluation.md) one more test. All twelve are implemented.

## Possible Decompositions

No split is recommended here. Summed per commit, the eight infrastructure commits are 172 added and 109 removed lines, and the twelve test commits are 276 added and 5 removed. The test commits also carry the selectors and helpers only they need, such as the archive targets and `stage_local_files`.

The commits, with what each test needs:

| | Commit | Needs |
|---|---|---|
| R1 | Apply upload metadata in one place, on the upload item | |
| R2 | Select upload row options by a row test id, not table position | R1 |
| R3 | Find the local file input through its navigation target | |
| R4 | Give remote file upload rows the row test ids of the other upload methods | R2 |
| R5 | Add test ids and a helper for the upload table's toggle-all checkboxes | R2 |
| R6 | Share the upload screenshot helper through UsesUploadActivity | |
| R7 | Wait for an upload row's datatype and genome selects to be enabled | R2 (same lines of `navigation.yml`) |
| R8 | Open the Histories activity through one navigation helper | |
| T1 | Test that an inactive user's upload fails with the activation error | nothing (integration) |
| T2 | Test pasting content with Spaces→Tabs from the Upload panel | R1, R2, R6 |
| T3 | Test uploading several local files picked in one selection | R3, R6 |
| T4 | Test archiving the current history from History options | R8 |
| T5 | Test pasting content with POSIX line conversion turned off | R2, R6 |
| T6 | Test uploading a gzipped file with Auto-decompress turned off | R2, R6 |
| T7 | Test Spaces→Tabs on one of several pasted links | R1, R2, T2's setter |
| T8 | Test deferring every pasted link from the upload table header | R5, R6 |
| T9 | Test uploading from a remote file source with row metadata | R4, R6, R7, T2's setter (integration) |
| T10 | Test deferring a file from a remote file source | R4 (which also adds `UrlUploadContext`), R6 (integration) |
| T11 | Test unarchiving a history from Archived Histories | T4 |
| T12 | Test that an archived history set as current shows the archived notice | T4 |

**Option A: one PR.** All 20 commits in the current order.

**Option B: infrastructure, then tests.** PR 1 is R1 to R8. PR 2 is T1 to T12. Existing upload and Histories tests cover the helpers PR 1 changes, but R4's remote-row ids, R5's header ids and `toggle_all_option` have no caller until PR 2.

**Option C: by area, two PRs.** Upload: R1 to R7, T1 to T3 and T5 to T10 (16 commits). History archiving: R8, T4, T11 and T12 (4 commits; `navigates_galaxy.py`, `navigation.yml`, `HistoryMessages.vue` and the new test file). The two share no code and can land in either order. They touch different parts of `navigation.yml` and `navigates_galaxy.py`.

**Option D: three PRs.** Option C with the upload PR cut in two. First, the changes to existing helper behavior with no new surface: R1, R2, R3, R6 and R7, which existing upload tests cover. Second, on top of it, R4, R5 and the nine upload tests. Third, independent of both, the archive PR.

**Option E: by test suite.** The integration tests run in a different CI job from the framework tests. PR 1 is T1 alone, which needs no infrastructure commit. PR 2 is everything else. A variant moves the remote-file work (R4, T9, T10) to the integration PR, which then needs R1, R2, R6, R7 and T2's setter first.

**Option F: by origin.** PR 1 is the original extraction: R1, R2, R3, R6 and T1 to T4, with T4 opening the Histories activity inline until R8 lands. PR 2 is the two expansions: R4, R5, R7, R8 and T5 to T12. The alt branches `selenium_upload_history_tests_alt_original_scope` and `_alt_first_expansion` are close to these cuts but lack later rounds' changes to the shared commits.

**Option G: by upload method.** After a shared base PR (R1, R2, R3, R6, R7), one PR for paste and local uploads (R5, T2, T3, T5 to T8), one for remote files (R4, T9, T10; T9 needs T2's `set_space_to_tab`, so it follows the paste PR or the setter moves into R2), one for archiving (R8, T4, T11, T12), and T1 with any of them.

Ordering inside any PR: R1 before R2; R2 before R4, R5 and R7; each test after the commits in its "Needs" column; T2 before T7 and T9; T4 before T11 and T12.

## Scopes considered

### As implemented (recommended)

Twelve E2E tests over the upload panel (all four row options, the header toggle-all, several files in one selection, remote-file row metadata and Deferred, an inactive user's upload) and history archiving (archive, unarchive, the archived notice), on eight test-infrastructure commits.

| Pros | Cons |
|---|---|
| <ul><li>Every `UploadRowOption` has a setter and a test; both URL-fetching methods run through `UrlUploadContext`; archiving is followed through to Unarchive.</li><li>All twelve pass under Playwright, and each was shown to fail when its behavior is broken.</li><li>No product change beyond test ids and one `data-description`.</li><li>Stays inside the upload panel and history archiving; nothing from the standing branch's other groups.</li><li>A reviewable size for one PR.</li></ul> | <ul><li>The remote-row remove test id has no test.</li><li>The Selenium backend has not run locally; CI is the first run of multi-file `send_keys` and of `is_selected` on the header checkbox.</li><li>The shared screenshot helper keeps a one-second sleep, now in nine tests.</li></ul> |

### Expand: a remove-row test with the staged-count fix

Add a test that stages two rows, removes one through `UploadItem.remove()` and uploads the rest, and make `remove()` keep `_item_count` right.

| Pros | Cons |
|---|---|
| <ul><li>Gives `remove()` and the remote-row remove id a caller.</li><li>Closes the one Codex finding left open.</li></ul> | <ul><li>`remove()` and its count behavior are base code the branch did not touch; the branch's share is one attribute.</li><li>A real fix has to renumber the handles of later rows, which runs into the row-handle redesign already deferred.</li><li>A third re-scope and another hardening round for a helper no test needs.</li></ul> |

### Expand: any of the second evaluation's deferred candidates

The "Free storage space" archive variant, `testId` on `UploadOptionDefinition`, splitting `upload_activity_helpers.py`, scoping `UploadMethodInlineContext`, row handles that survive a re-sort, or a state wait in place of the screenshot helper's sleep.

| Pros | Cons |
|---|---|
| <ul><li>Covers the archive wizard's second tab.</li><li>Tidies helper limits that reviewers flagged.</li></ul> | <ul><li>None covers code the branch adds; each is base code or a new feature area.</li><li>The export variant is a new integration class with Celery, a writable file source and new selectors.</li><li>Inline scoping belongs to the workflow tests group.</li><li>A file split would bury the branch's changes among about 1100 moved lines.</li></ul> |

### Contract

Drop the remote-row remove id, the archive tests, or the round-two infrastructure commits (R6, R7).

| Pros | Cons |
|---|---|
| <ul><li>Smaller PR; removing the remove id leaves nothing untested.</li></ul> | <ul><li>Without the id, remote rows are the only staged table where `row_remove_button` fails, which is the inconsistency R4 exists to remove.</li><li>R6 is used by nine tests and R7 fixes a race the remote metadata test can hit.</li><li>Splitting archive out is a decomposition (option C), not a scope cut.</li></ul> |

## Follow-ups

None is needed for this branch.

- A remove-row test, with `UploadItem.remove()` keeping the staged count and later handles right.
- UI test of archiving with an export record ("Free storage space"): needs Celery tasks, a writable file source and selectors in `HistoryArchiveExportSelector.vue`.
- Scope `UploadMethodInlineContext`'s selectors to its panel. Hand this to the workflow tests group, whose `test_workflow_run.py` holds its only tests.
- Staged-row handles that follow their row through a re-sort.
- Split `upload_activity_helpers.py` (1166 lines) in a PR of its own after this lands.
- Replace the `UX_RENDER` sleep in `upload_screenshot_when_startable` with a wait on the Start button's enabled style.
- Make `select_set_value` fail when the value is not an option.
- Move the option test id stems onto `UploadOptionDefinition` only if a reviewer asks; it is about ten lines.
- Run the Selenium backend. This host has no chromedriver, so CI is the first run.
- Update the branch record's `index.md` Scope section, which still describes four tests.

## Observations for John

Not fixed, per the branch rules. No debrief found a product bug that fails a test.

Product:
- **Duplicate `restore` action id.** `client/src/components/History/useHistoryCardActions.ts` gives Restore (deleted history) and Unarchive (archived view) the id `restore`, so both render as `g-card-action-restore-history-<id>`. A deleted, archived history in the Archived tab showed one button, so the branch's `unarchive` target is not ambiguous there.
- **Staged upload table wider than its panel at 1280px.** Clicking a row option scrolls the table sideways and hides the name column. A user at that width has to scroll to reach the options.
- **Header "Auto-decompress" label cut off in advanced mode** ("Auto-decompre"); the row label is not.
- **Inline workflow upload panels each render `id="local-file-input"`**, so the id repeats when several are mounted.
- **The archive button is a class in the simple wizard and an id of the same name in the export wizard** (`archive-history-btn`), so one selector cannot cover both.
- **The history panel has no name hook for a history that cannot be renamed**, such as an archived one; the archived-notice test checks the card's Current marker instead.

Test helpers and compatibility:
- **`set_dbkey` does nothing for an unknown build.** `select_set_value` types the value and presses Enter when no option matches, and never checks what was picked.
- **Removed `paste_links_row_deferred_checkbox` / `_label` targets.** They exist on `release_26.1` and `release_26.2`, and the stock `core.deferred` tour used one. The tour is updated in the same commit. An out-of-tree tour using the old names would fail to load on `dev`, and a backport would need the tour change with it.
- **`UploadItem.remove()` leaves the staged item count unchanged**, so `start_and_wait_for_uploaded_hids()` after a removal looks for a row that is gone.
- **Auto-decompress off stores a gzipped BED with a datatype the API test marks unstable** (`binary` today, perhaps `bed.gz` later), so the E2E test asserts only that it is not `bed`.

## Details

<details>
<summary>What the branch adds and which committed test exercises it</summary>

Checked by grepping the working tree for each name.

| Added | Exercised by |
|---|---|
| `apply_metadata`, `_set_select` | Every staged upload with metadata; `_set_select` through `set_extension` and `set_dbkey` in T2, T5, T9 and existing tests |
| `set_space_to_tab` | T2, T7, T9 |
| `set_to_posix_lines` | T5 (off) |
| `set_auto_decompress` | T6 (off) |
| `set_deferred` through `_set_option` | T10, existing `test_deferred_upload` and `test_upload_deferred` |
| `_toggle_checkbox`, `is_option_checked`, `is_row_option_checked` | Every option setter; T8 calls `is_row_option_checked` directly |
| `toggle_all_option`, `header_option_checkbox` / `_label` | T8, with `deferred` |
| `UrlUploadContext` | Paste links: T7 and the existing deferred tests. Remote files: T10 |
| `stage_local_files`, `set_file_input` with a list, `local_file_input` | T3 |
| `upload_screenshot_when_startable`, `method_heading` | Nine tests, two of them existing data library tests |
| `row_extension_select` / `row_dbkey_select` enabled-only | T9 and existing metadata tests |
| `row_option_checkbox` / `_label` | Every option setter; the stock `core.deferred` tour, run by `test_stock_tours` |
| `progress_error`, `upload-file-error` | T1 |
| `navigate_to_histories_activity` | Its four callers: T4, T11, T12 and existing shared and published histories tests |
| `history_panel_archive`, `options_archive_history`, `archive_button`, `archived_alert` | T4 |
| `navigate_to_archived_histories`, `archived_tab`, `archived_tab_active` | T4, T11, T12 |
| `histories_unarchive`, `history_card.unarchive` | T11 |
| `history_card.set_as_current` / `current`, `archived_message`, `history archived message` | T12 |
| `upload-row-N-options` in four method views | Local: T6. Paste content: T2, T5. Paste links: T7, T8. Remote: T9, T10 |
| Remote rows' `-name`, `-extension`, `-dbkey` ids | T9 |
| Remote rows' `-remove` id | No test |
| `uploadOptionTestIds` row stems | All four, by T2, T5, T6 and T10 |
| `uploadOptionTestIds` header stems | `deferred` by T8; the other three come from the same typed map |

Partial coverage that does not matter: the POSIX and Auto-decompress setters are only driven to "off", which is the direction that differs from the default, and the header toggle is only driven for Deferred, the one option with an end state visible in the history.

The one gap, the remote-row remove id, does not matter. It is one attribute matching the three other method views. `UploadItem.remove()` and `row_remove_button` are unchanged base code with no caller on `dev`, and the client's own `LocalFileUpload.test.ts` uses the same id. The first evaluation asked for the id so remote rows have the full set.

</details>

<details>
<summary>The second evaluation's deferred candidates, revisited</summary>

- **"Free storage space" archive variant. Follow-up.** Unchanged: the export tab needs `enable_celery_tasks` and a writable file source, an export record made first, and new selectors. The API side is covered by `test/integration/test_history_archiving.py`. It is a new integration class, not an addition to this one.
- **`testId` on `UploadOptionDefinition`. A reviewer's call.** The map is typed `Record<UploadOptionKey, string>`, so it cannot miss an option, and it keeps a test hook out of the product's option model.
- **Splitting `upload_activity_helpers.py`. Follow-up PR.** The file was 1094 lines at the base and is 1166 now. A split is a pure move of base code and would hide this branch's changes.
- **`UploadMethodInlineContext` scoping. Follow-up with the workflow tests group.** The whole context is page-wide, not only the new option targets, and no test on this branch uses it. The workflow group is a constraint boundary for this branch.
- **Row handles surviving a re-sort. Follow-up.** It needs a per-row identity in four Vue tables. No test here sorts and then stages, and the expected end states already read the rows at start time.
- **`UploadItem.remove()` and the staged count. Follow-up.** Covered above as the remove-row expansion.
- **State wait replacing the one-second sleep. Follow-up.** The sleep was moved from an existing test helper, not added. Sharing it raised its cost to about nine seconds a run, which is small. A replacement has to wait on a computed style, and getting that right on both backends is its own change. No flake has been seen with the sleep.

</details>

<details>
<summary>Constraints and remaining validation</summary>

Group boundaries: every test is in the upload panel or history archiving. Nothing comes from the workflow, interactive tool, tool form or Activity Bar, masthead and flatten groups.

Product changes: test ids, one `data-description`, and the stock tour's component reference. `UploadTableOptionsCell.vue` swaps an if-chain for the id map and keeps the two existing ids.

Both expansions John accepted without sign-off have been used. A further change of scope would park the branch for his decision, and nothing found here justifies that.

Still to validate: the Selenium backend.

</details>
