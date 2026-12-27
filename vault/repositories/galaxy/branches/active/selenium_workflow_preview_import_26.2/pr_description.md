Follow-up to 🔀 #24618 - browser tests for the ways a user picks up someone else's workflow: Import and Run on a public workflow's preview, and `run_form=true` TRS launch links.

***Tests and test helpers only: no product code changes, and no bug found. The one file under `client/` is `navigation.yml`, the selector list the browser tests read.*** The five tests passed on unmodified `release_26.2` code in local Playwright runs.

#24618 fixed launch links that had been broken since the 26.1 import wizard rewrite. The browser tests didn't catch it: they clicked the wizard's Import button themselves, so they passed without any auto-import. Three paths beside that fix still have no browser test on `release_26.2`: the preview's Import button, its Run button, and `run_form=true` launch links. ***That is why this targets `release_26.2` and not `dev`: the launch links broke on a release branch, in paths no browser test was really exercising.***

| A second user previews a public workflow | An anonymous visitor |
|---|---|
| ![Workflow Preview with Import and Run enabled](screenshots/public_workflow_preview.png) | ![The same preview with Import disabled](screenshots/public_workflow_preview_anonymous.png) |

| Test | What a user does | What it checks |
|---|---|---|
| `test_import_from_preview` | Clicks **Import** on the preview | The new tab says the workflow was imported, and the user has exactly one new copy |
| `test_run_from_preview_and_import` | Clicks **Run**, then imports from the run form | The run form renders for that workflow, and the user has exactly one new copy |
| `test_preview_import_requires_login` | Opens the preview logged out | Import is disabled and its title says to log in |
| `test_auto_import_by_trs_url_run_form` | Follows a `trs_url=…&run_form=true` link | Lands on `/workflows/run` for the single workflow imported, and it is the linked Dockstore tool |
| `test_auto_import_by_trs_id_run_form` | Follows a `trs_id=…&trs_version=…&run_form=true` link | The same, and the imported version is the one in the link |

***These don't repeat #24618's tests.*** Its browser tests stop at the workflow list. Its vitest cases check, against a mocked import, that a `trs_url` link asks the router for the run page; for `trs_id` links they check only that the run flag reaches the import component. The two TRS tests here follow the whole link in a browser against live Dockstore.

***The two TRS tests check the URL and the imported workflow, not a rendered run form.*** The Dockstore workflow's tools aren't installed on test servers, so its run page shows a "cannot be executed" alert. `test_run_from_preview_and_import` is the test that asserts a rendered run form.

<details><summary>Commits and the shared helper</summary>

Two commits, 5 files, +106/−11.

1. **Baseline tests.** The five tests, three `navigation.yml` selectors for buttons that already exist, and the shared state of `TestPublishedWorkflowsGrid` moved onto the class, which it needs now that the class has more than one test.
2. **`workflow_preview_open(name, tab=None)`** in `navigates_galaxy.py`. It opens a workflow's preview from My workflows or another list tab. The three preview tests use it, and so does the existing `test_workflow_management.py::test_view`.

The Import button opens the legacy `/workflow/imp?id=` route in a new tab. `test_import_from_preview` is the only browser test that goes through that route.

![The message page the Import button opens](screenshots/public_workflow_preview_import_message.png)

</details>

## Risks

Risks are minimal - this change doesn't lock Galaxy into particular difficult to change choices (a two-way door). It adds tests and one test helper. The two TRS tests need live dockstore.org and use the same skip as the Dockstore tests already in that file: they skip when its home page is unreachable, and fail if the registry's API errors.

## Context

Builds on 🔀 #24618, which fixed the launch links and their existing tests. Alternative kept on 🌿[`selenium_workflow_preview_import_26.2_alt_original_scope`](https://github.com/jmchilton/galaxy/tree/selenium_workflow_preview_import_26.2_alt_original_scope) - the same branch without `test_import_from_preview`. Alternative kept on 🌿[`selenium_workflow_preview_import_26.2_alt_run_button_hook`](https://github.com/jmchilton/galaxy/tree/selenium_workflow_preview_import_26.2_alt_run_button_hook) - adds a `data-description` test hook to the preview's Run button, where this branch finds it by its link and changes no client component. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>Keep the scope as implemented: both ways to import from the preview, the anonymous state, and the two launch-link tests.</summary>

- An earlier evaluation recommended adding the preview's own Import button; that is now `test_import_from_preview`.
- Left as follow-ups:
  - An assertion that a workflow's owner sees Edit and not Import.
  - A vitest file for `WorkflowPublishedButtons.vue`, which would cover every button state more cheaply and suits `dev` better.
  - The same Import link on the published workflow page and in embedded workflows.
- Not taken:
  - A test hook on the Run button (a client change, kept on the alt branch).
  - A local TRS fixture so the launch-link tests could assert a rendered form (far larger than this branch).
  - WorkflowHub `run_form` cases (same client code path as the Dockstore ones).
- The preview tests and the TRS tests share no code, so they could be split into two PRs.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_workflow_preview_import_26.2/scope_evaluation/). Run via Claude Fable 5.2 at default effort.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>No structural regression and nothing worth a code change.</summary>

- `workflow_preview_open` earns its place: three call sites in two files, on top of the existing retrying card lookup.
- The optional `tab` on `_workflow_card_action` was the main thing questioned. Moving it into `workflow_index_open` would relocate the one branch into a helper with about 50 call sites without removing it; folding the tab-opening helpers together is a fair follow-up on `dev`.
- The Run button selector matches on its link, where its neighbour uses a `data-description` hook. It is scoped to the preview modal, and the test asserts the run URL right after the click.
- `navigates_galaxy.py` grows from 4,021 to 4,028 lines.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_workflow_preview_import_26.2/thermo_nuclear_review/). Run via Claude Fable 5.2 at default effort.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>The existing tests stay as they are; the anonymous Import test was added.</summary>

- `test_preview_import_requires_login` was added because the preview is the one place an anonymous visitor meets the Import button, and `release_26.2` has no unit or browser test for `WorkflowPublishedButtons.vue`.
- Both import tests record the user's workflow ids before clicking, so a retry after a late failure still passes.
- The two launch-link tests stay separate: the URL and id links go through different client code.
- Not added: the owner's view of the preview, proof that a disabled Import click does nothing, and the error paths of `/workflow/imp`.
- Selectors come from `navigation.yml`, waits are explicit, there are no sleeps, and setup goes through populators.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_workflow_preview_import_26.2/test_challenges_debrief/). Run via Claude Fable 5.2 at default effort.

</details>

### ✅ Second Frontier Model Review

<details><summary>Three findings, two fixed; the launch-link tests not asserting a rendered run form stays a known limit.</summary>

- Fixed: the launch-link tests checked the imported version but not which Dockstore tool was imported. They now assert `trs_tool_id` as well.
- Fixed: the two logged-in import tests repeated their setup and now share one helper.
- Not fixed: both launch-link tests would still pass if the run page's own data request failed. Asserting on the page needs a TRS-served workflow built from local tools.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_workflow_preview_import_26.2/codex_review/). Run via gpt-6.3-astra at none effort.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>No refactoring of the base branch was performed; the one helper is already its own commit.</summary>

The tests commit stays first so it can stand alone, and the helper commit after it removes the local copy it replaces.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_workflow_preview_import_26.2/baseline_refactor/). Run via Claude Fable 5.2 at default effort.

</details>

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All 6 items pass.</summary>

- [x] What does the user see when it fails? A developer sees a timeout naming what was waited on, or an assert that prints the offending values.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? N/A - the branch adds browser tests only, no unit tests.
- [x] Are baseline tests in their own leading commits (if applicable)? Yes - `d4b6904c585` leads with the tests and three selectors; `d7af0650dd1` follows with the shared helper.
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_workflow_preview_import_26.2/pr_checklist/). Run via Claude Fable 5.2 at medium effort.

</details>

## How to test the changes?
- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).

## License
- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
