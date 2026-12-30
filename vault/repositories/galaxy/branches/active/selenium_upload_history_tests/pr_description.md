Follow-up to 🔀 #25559 - browser tests for the Upload panel's row options and for archiving a history, on the upload helpers that PR moved; tests and test helpers only, no CLI.

On `dev`, browser tests tick one option in the Upload panel's staged table: Deferred, on a pasted link. None changes Spaces→Tabs, POSIX line conversion or Auto-decompress, defers a remote file, or uses the header checkboxes that set an option on every row, and none archives or unarchives a history through the UI. API tests cover what the server does with these settings, not whether the checkbox sends them. These twelve tests cover those paths, plus picking several files at once and an inactive user's refused upload.

| Defer every pasted link from the header | An inactive user's upload | An archived history set as current |
| --- | --- | --- |
| ![Paste Links/URLs with two URLs staged; Deferred is checked in the table header and on both rows](screenshots/upload_activity_paste_links_all_deferred.png) | ![Orange banner saying the account is not activated, and Upload Progress showing Pasted Dataset 1 failed with "Action requires account activation."](screenshots/user_activation_inactive_upload.png) | ![Archived Histories with one card showing Unarchive, View and a disabled Current button; the history panel shows the orange "History has been archived" notice](screenshots/history_panel_archived_notice.png) |

***No product behavior changes, and no bug is fixed: the tests pin what `dev` already does. The client changes are test ids, one `data-description` and the test selectors in `navigation.yml`; one step of the stock Deferred tour points at a renamed selector.***

***The first eight commits refactor the test helpers and add test ids; each of the twelve after them adds one test.***

| Test | In the browser | Checked afterwards |
| --- | --- | --- |
| `test_paste_content_spaces_to_tabs` | Paste content, tick Spaces→Tabs | Content is tab-separated, three columns |
| `test_paste_content_without_posix_lines` | Advanced mode, untick POSIX | Content is `a`, no newline added |
| `test_paste_links_spaces_to_tabs` | Two links, Spaces→Tabs on one | Only that dataset is converted |
| `test_paste_links_toggle_all_deferred` | Two links, tick Deferred in the header | Both rows are checked and both datasets end deferred |
| `test_upload_files_from_one_selection` | Pick two local files in one selection | Two datasets with the right names and datatypes |
| `test_upload_without_auto_decompress` | Advanced mode, untick Auto-decompress on a `.bed.gz` | Stored at the compressed size, and not as `bed` |
| `test_upload_from_remote_file_source_with_metadata` | Remote file with a name, type, genome and Spaces→Tabs | Name, datatype, genome build and converted content |
| `test_upload_from_remote_file_source_deferred` | Remote file, tick Deferred | Deferred, with the source URI of the file picked |
| `test_inactive_user_cannot_upload` | Register without activating, paste and start | The activation error shows and the history stays empty |
| `test_archive_current_history` | History options → Archive | Another history becomes current; the archived one is listed only under Archived Histories |
| `test_unarchive_history` | Archived Histories → Unarchive | The history is back under My Histories |
| `test_archived_history_set_as_current_shows_notice` | Archived Histories → Set as Current | The history panel shows the archived notice |

Each test was also run with the behavior it covers broken or its option left unset, and failed at the step that checks it.

***All twelve pass under Playwright, the only backend pull request CI uses. The nine in `lib/galaxy_test/selenium` also pass under Selenium, in a manual run of the weekly Selenium job linked under Risks. The three integration tests have run only under Playwright, the one backend CI uses for them.***

***Two navigation targets are removed, `paste_links_row_deferred_checkbox` and `_label`; their only user in the repository outside the upload helpers, the stock Deferred tour, is updated here.***

<details><summary>What the eight leading commits change for test authors</summary>

- **Row options by name.** `stage_paste_content`, `stage_local_file`, `stage_paste_links` and `stage_remote_file` take `space_to_tab`, `to_posix_lines`, `auto_decompress` and `deferred` in their metadata, on any upload method that shows the option (`to_posix_lines` and `auto_decompress` need `activate_advanced_mode()`). Each option's checkbox is found by a row test id (`upload-row-N-options`) and an option test id, not by its position in the table.
- **Header checkboxes.** `toggle_all_option("deferred")` ticks the table header's checkbox, and `is_row_option_checked(row, option)` reads a row.
- **Remote file rows** get the name, extension, dbkey and remove test ids the other three methods already had, plus the new options id, so the metadata `stage_remote_file` already accepted now works.
- **Several local files.** `stage_local_files([...])` sets them in one file-chooser selection.
- **Screenshots.** `upload_screenshot_when_startable(label)` is available to every upload test class. It moves the pointer to the method heading first, so no tooltip is caught in the picture.
- **Selects.** A row's datatype and genome selects are matched only once enabled, which removes a race while the upload configuration loads.
- **Histories.** `navigate_to_histories_activity()` is the one place that opens the Histories activity; `navigate_to_archived_histories()`, `history_panel_archive()` and `histories_unarchive()` are new.

</details>

<details><summary>Navigation targets removed</summary>

`upload_activity.paste_links_row_deferred_checkbox` and `paste_links_row_deferred_label` are replaced by `row_option_checkbox(row, option)` and `row_option_label(row, option)`, which work for every upload method and option. The stock `core.deferred` tour used one of them and is updated in the same commit. Galaxy resolves tour targets when it starts, so the two changes have to land together.

</details>

## Risks

Risks are minimal - this change doesn't lock Galaxy into particular difficult to change choices (a two-way door).

<details><summary>Risk Details</summary>

- A tour in a server's own tour directory that uses `upload_activity.paste_links_row_deferred_label` or `_checkbox` would stop Galaxy from starting until it switches to `row_option_label(row=N, option=deferred)` or `row_option_checkbox(...)`. Galaxy resolves tour targets at startup and an unknown one raises.
- Pull request CI runs these tests under Playwright only. A [manual run of the weekly Selenium job](https://github.com/jmchilton/galaxy/actions/runs/52656218522) on this branch passed all nine tests in `lib/galaxy_test/selenium`; its two failures are `test_build_paired_list_swapped` and `test_shift_click_selects_a_range`, which this PR does not touch. The three integration tests have not run under Selenium.
- The shared screenshot helper keeps a one-second sleep that it had as a private helper of one test class. Nine tests now call it, two of which already had the sleep, so it adds about seven seconds, split across two CI workflows. The unarchive test has one more, for its toast.
- `test_inactive_user_cannot_upload` registers an `example.org` address, as the other tests in that file do.

</details>

<details><summary>Risk Review Advice</summary>

The part worth a look is the test id scheme in `uploadOptionTestIds.ts` and the four upload method views: `upload-row-N-options` on the options cell, `<option>-toggle` on a row's checkbox and `<option>-toggle-all` on the header's. The two ids that existed before, `deferred-toggle` and `auto-decompress-toggle`, keep their names. The other choice to check is that the archive tests set up through the API when the UI path is not what they test, and read `archived` back through the API.

</details>

## Context

Builds on 🔀 #25559, which moved the Upload Activity helpers into `galaxy.selenium`. Part of 🌿[galaxy_ui_driver](https://github.com/jmchilton/galaxy/tree/galaxy_ui_driver), where four of these tests were first written to cover what its `gxui` CLI drives; the CLI is not in this PR. Alternative kept on 🌿[selenium_upload_history_tests_alt_original_scope](https://github.com/jmchilton/galaxy/tree/selenium_upload_history_tests_alt_original_scope) - only those four tests, on three helper refactors. Alternative kept on 🌿[selenium_upload_history_tests_alt_first_expansion](https://github.com/jmchilton/galaxy/tree/selenium_upload_history_tests_alt_first_expansion) - everything here except the deferred remote file test. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All six items pass.</summary>

- [x] What does the user see when it fails? A developer sees which wait timed out or the value that was wrong, for example "deferred option of upload row 2 to be checked".
  <details>

  - `_toggle_checkbox` in `upload_activity_helpers.py` names the option, the row or table header, and the state it waited for.
  - An option the upload method doesn't offer times out on its navigation target, such as `upload_activity.row_option_checkbox`.
  - `stage_local_files([])` fails with "stage_local_files needs at least one file to select".
  - The polling waits in `test_archive_current_history` each say what they waited for, such as "current history to switch away from the archived history".
  - Most dataset assertions compare whole values or print the dataset. `test_inactive_user_cannot_upload` prints the error text it found.
  - The three `["archived"]` assertions in `test_history_archive.py` print the history they read.

  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, the twelve E2E tests drive the UI and check what the user ends up with; the table above lists the outcome each one checks.
- [x] Are baseline tests in their own leading commits (if applicable)? N/A for baseline tests; the eight refactor and test id commits all come before the first new test.
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_upload_history_tests/pr_checklist/). Run via Claude Opus 5.6 at high effort.

</details>

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>Keep as implemented: the scope is coherent and nothing needs to be added or removed before review.</summary>

Every helper, navigation target and test id the branch adds is exercised by a committed test, except the remove test id on remote-file rows, which is one attribute matching the other three upload methods. Two earlier evaluations recommended the eight tests added to the first four. Left as follow-ups: a remove-row test, archiving with an export record, splitting the 1,166-line upload helper module, and replacing the screenshot helper's sleep with a state wait. The report lists six ways to split the twenty commits and recommends none.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_upload_history_tests/scope_evaluation/). Run via Claude Fable 5.2.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>Nothing structural found in the final round; earlier rounds' findings are fixed.</summary>

The branch removes more special cases than it adds: the `paste-links` checks and the test id if-chain are gone, and `apply_metadata` is the one place that walks metadata keys. Tests call contexts and items, those call navigation targets, and no test holds a raw selector. Not acted on: `method_heading` is two component classes and not a test id, because a test id would change the shared `BreadcrumbHeading` component for a target that is only hovered; and cosmetic ordering inside the helper classes.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_upload_history_tests/thermo_nuclear_review/). Run via Claude Fable 5.2.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>Every new test was run with what it exercises broken or its option left unset, and failed at the step that checks it.</summary>

The challenge tightened three things. The deferred remote file test also asserts the dataset's source URI, since a deferred dataset is never fetched and nothing else says which file was picked. `test_paste_links_spaces_to_tabs` compares a sorted list of (name, content) pairs, so a duplicate dataset fails it. `stage_local_files([])` fails before touching the browser. Not acted on: `UploadItem.remove()` leaves the staged item count unchanged; it is unchanged from `dev` and no test calls it.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_upload_history_tests/test_challenges_debrief/). Run via Claude Fable 5.2.

</details>

### ✅ Second Frontier Model Review

<details><summary>Three review rounds, twelve findings, eight fixed.</summary>

The last round reported four findings and three are fixed: the deferred remote file test checked only the state, the pasted-links test could hide a duplicate dataset, and an empty local file selection behaved differently on the two browser backends. The one left is `UploadItem.remove()` and the staged item count, as above.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_upload_history_tests/codex_review/). Run via gpt-6.2-sol at high effort.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>Eight refactor and test-infrastructure commits sit ahead of twelve one-test commits.</summary>

Seven of the eight are the upload helpers and selectors and one is the Histories navigation helper. Each test commit adds its test plus at most the one metadata key, setter or selector that test alone introduces. All eight come before the first test, so they could be reviewed or split off on their own without reordering.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_upload_history_tests/baseline_refactor/). Run via Claude Fable 5.2.

</details>

## How to test the changes?
- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).
- [x] This is a refactoring of components with existing test coverage.

## License
- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
