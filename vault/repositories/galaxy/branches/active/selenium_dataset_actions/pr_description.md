Tests ahead of 🌿[galaxy_ui_driver](https://github.com/jmchilton/galaxy/tree/galaxy_ui_driver) - browser tests for dataset pages that have none: the Datasets list, the error report form, the Datatypes tab's change and convert, Copy Link and tool logs.

On `dev` no E2E test opens the Datasets list. A user can search every dataset they own there, delete or copy the selected ones, and jump to a dataset's history, and all of it could break without a browser test failing. The same holds for sending an error report from a failed dataset's bug icon, for changing or converting a datatype on the Datatypes tab, for Copy Link, and for the tool output shown on Dataset Details. This adds nine tests and extends a tenth. Each drives one of those the way a user does, then checks what the page shows and, where data changes, the result over the API. The error report test reads the email Galaxy sent.

![Datasets list with one row ticked, showing Copy Selected and Delete Selected](screenshots/datasets_list_row_selected.png)

***This is a test PR. The client changes are two ids, four classes and one `<span>` for the tests to select on; nothing a user sees or does changes. No bug is fixed; the tests describe how `dev` behaves today.***

***They are one group: things a user does with a dataset they already have, that no browser test did. They split by page if smaller PRs are easier to review.***

***The tests stand on their own: nothing from `galaxy_ui_driver` is needed or included, and every helper added is used by a test here.***

| Test | What the user does | What is asserted |
| --- | --- | --- |
| `test_datasets_list_spans_histories` | Opens Datasets from the Activity Bar and searches | Datasets from two histories, newest first; a search for one name; the no-match message |
| `test_datasets_list_delete_selected` | Ticks a row, Delete Selected, confirms | The row goes and the bulk buttons with it; over the API that dataset is deleted and its neighbor isn't |
| `test_datasets_list_copy_selected` | Ticks a row, Copy Selected, picks a history | A new row in the target history; over the API the target holds that one dataset with its content, and the source is untouched |
| `test_datasets_list_history_link` | Clicks a row's history | That history becomes current and the panel shows the one dataset, with `hid:1` in the search box |
| `test_report_error_from_history_item` | Clicks a failed dataset's bug icon and sends a report | Tool id, exit code message and stderr on the error page; the mock email's recipients, subject and body |
| `test_history_dataset_change_datatype` | Picks a New Type on the Datatypes tab and saves | The alert, the extension over the API, and the type shown on reopening |
| `test_history_dataset_convert_datatype` | Picks a target type and clicks Create Dataset | A new dataset with the converted extension and content |
| `test_history_dataset_copy_link` | Clicks Copy Link | The clipboard holds the Download button's URL |
| `test_dataset_details_tool_logs` | Opens Dataset Details | The tool's stdout and stderr, which differ |
| `test_history_related_filter` (extended) | Clicks Show Related Items a second time | The filter clears and the hidden dataset returns |

Each Datasets list test was also run with the behavior it covers broken in `DatasetList.vue`, and failed: Copy Selected copying every row, Delete Selected skipping the delete, the search ignoring its text, and the history link dropping its hid filter. All ten pass locally under Playwright. The error report test is under `test/integration_selenium` because it needs `error_email_to` and a mock mail server.

<details><summary>Screenshots the tests take</summary>

The list after Delete Selected:

![Datasets list after the delete, one row left and a "Deleted 1 dataset." toast](screenshots/datasets_list_row_deleted.png)

After Copy Selected:

![Datasets list with the copy in the target history above the two source rows](screenshots/datasets_list_copied.png)

After clicking a row's history link:

![History panel switched to the linked history, filtered to hid:1](screenshots/datasets_list_history_link.png)

The Issue Report form on a failed dataset's Error tab, and after sending:

![Issue Report form below the job messages and tool stderr](screenshots/dataset_error_report_form.png)

![The form replaced by "Your error report has been sent"](screenshots/dataset_error_report_sent.png)

The Datatypes tab after a change and after a conversion:

![Datatypes tab with the "Changed the type to bed." alert](screenshots/dataset_edit_change_datatype.png)

![Datatypes tab with the conversion alert and the converted dataset in the history](screenshots/dataset_edit_convert_datatype.png)

</details>

<details><summary>Client and helper changes</summary>

- Ids `dataset-attributes-datatype-save` and `dataset-attributes-convert` on the Datatypes tab's two buttons. Other buttons on this form already have ids.
- Classes `error-btn` and `copy-link-btn` on the history item's buttons, next to the existing `download-btn` and `info-btn`; `dataset-error-tab` on the dataset view's Error tab; `email-report-result` on the Issue Report form's result alert.
- `SwitchToHistoryLink.vue` wraps the history's name in `<span class="history-link-name">`, so a test can read the name without the link's tooltip text. This component is shared by other lists; under the Invocations list's two-line clamp it renders pixel for pixel the same with the span (checked in Chromium).
- `navigation.yml` gains `datasets`, `dataset_error` and `email_report` components and a few selectors on existing ones.
- `NavigatesGalaxy` gains one helper per user action (`datasets_list_select_row`, `edit_dataset_convert`, `history_panel_item_copy_link`, ...).
- One commit is a refactor: `history_selector_modal_select` replaces the same two lines in `history_panel_switch_to` and the upload helper, and the copy test uses it.

One test per commit, grouped by page, so the commits can be read one at a time and split by page.

</details>

## Risks

Risks are minimal - this change doesn't lock Galaxy into particular difficult to change choices (a two-way door).

<details><summary>Risk Details</summary>

- Ten more browser tests add CI time and ten more places for a flaky failure. The tests add no fixed sleeps of their own. Datasets list reads are retried, and those after a search or bulk action first wait for a row to appear or go.
- The span inside `SwitchToHistoryLink.vue` changes the DOM of every history link that component renders. It is unstyled.
- The change-datatype test asserts the alert's exact text, `Changed the type to bed.`, so rewording that message means updating the test.

</details>

<details><summary>Risk Review Advice</summary>

The tests are the thing to read: whether each one would fail for a real regression, and whether its waits are sound. The Datasets list reloads after a search and after each bulk action, and `test_datasets_list.py` is where a timing mistake would be.

</details>

## Context

Builds on 🔀 #24347, which added E2E tests for tagging a history item and the Attributes tab's Auto-detect. Part of 🌿[galaxy_ui_driver](https://github.com/jmchilton/galaxy/tree/galaxy_ui_driver), a standing branch that drives Galaxy's UI from a command line with the E2E helpers; these tests were written there and are used to keep the dataset helpers it calls tested. Alternative kept on 🌿[selenium_dataset_actions_alt_original_scope](https://github.com/jmchilton/galaxy/tree/selenium_dataset_actions_alt_original_scope) - the first seven tests alone, without Delete Selected, Copy Selected and the history link. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>Recommends the scope as implemented: the seven extracted flows plus the Datasets list's three actions that change data or navigate.</summary>

- Considered and declined: the per-row action menu, select-all and multi-row bulk actions, sorting, pagination and column toggles, and moving the three newer tests to a child branch.
- Two follow-ups recorded: a Purge test from the row menu, and the "delete 1 datasets" wording in the bulk delete confirmation.
- The commits split by page into three PRs with no ordering between them, if that is preferred.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_dataset_actions/scope_evaluation/). Run via Claude Fable 5.2 at default effort.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>No structural problem; three of seven points acted on.</summary>

- The four Datasets list tests registered a user each; that is now one `setup_with_driver` override.
- `history_selector_modal_select` was extended to the upload helper, its third copy.
- The two row-assertion helpers got type annotations.
- Left: one-line driver helpers, the wait before each retried row read, and selector order in `navigation.yml`.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_dataset_actions/thermo_nuclear_review/). Run via Claude Fable 5.2 at default effort.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>One of the ten tests changed; the other nine stand.</summary>

- The history link test now asserts the search box reads `hid:1`, so a regression that hides the sibling dataset without showing a clearable filter fails.
- Not added: the row action menu, cancelling the delete dialog, and error report variants covered by `test/integration/test_error_report.py`.
- Every test depends on existing `dev` behavior, so none fails on the base. The four Datasets list tests were later run against a deliberately broken client and each failed.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_dataset_actions/test_challenges_debrief/). Run via Claude Fable 5.2 at default effort.

</details>

### ✅ Second Frontier Model Review

<details><summary>Five findings from a static review; three acted on.</summary>

- The copy test now keeps an unselected dataset and asserts it isn't copied.
- The search test searches `first.txt`, which is only in the dataset's name.
- The change-datatype test waits for the history item before reopening the editor.
- Left: the Copy Link test compares against `build_url`, which would differ from the browser's origin only for a test URL with an explicit default port.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_dataset_actions/codex_review/). Run via gpt-6.3-astra.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>One refactoring commit, <code>Add history_selector_modal_select</code>, sits just before the copy test.</summary>

It moves two lines that `history_panel_switch_to` and `UploadContext.select_target_history` shared into one helper, with no change in behavior. Four smaller candidates stay in their test commits because each depends on something that commit adds.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_dataset_actions/baseline_refactor/). Run via Claude Fable 5.2 at default effort.

</details>

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All six items pass.</summary>

- [x] What does the user see when it fails? Nothing changes for users; a developer sees the selector that timed out, or the actual and expected values.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes. The branch adds browser tests, and they check what the user sees and, for changes to data, the result over the API or in the email sent.
- [x] Are baseline tests in their own leading commits (if applicable)? N/A, the whole branch tests existing behavior.
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_dataset_actions/pr_checklist/). Run via Claude Opus 5.6 at high effort.

</details>

## How to test the changes?

- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).

## License

- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
