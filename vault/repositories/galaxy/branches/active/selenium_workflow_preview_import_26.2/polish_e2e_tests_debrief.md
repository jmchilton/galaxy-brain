Run via Claude Fable 5.2 at default effort.

The two tests added by the re-scope now capture screenshots, and `test_import_from_preview` checks the import message through the existing `assert_success_message` helper; nothing else in the branch's E2E tests needed polishing, and no client component changed.

Not acted on:

- **Run button `data-description` hook.** `workflows.preview_run_button` still selects by href. The hook is a client component change and is already parked on [the run_button_hook alt](alts/run_button_hook.md).
- **`assert_disabled()` for the anonymous Import button.** The test still reads `aria-disabled` directly. The Selenium backend's `assert_disabled` uses `is_enabled()`, which looks at the `disabled` attribute and may not see a button that is only `aria-disabled`. Teaching it about `aria-disabled` is a helper change I could not test, since this host has no Selenium backend.
- **Asserting on the TRS run page's content.** The two `run_form=true` tests still wait for the URL path and then assert through the API. What the run page shows depends on which tools the server has. Without them it shows the "Workflow cannot be executed" alert, which has no test hook; adding one is a client change.
- **Anonymous Run button.** The preview's Run button is also disabled for anonymous users, and the test does not assert it. That is new coverage, not polish, and the href selector may not match a disabled button.

<details>
<summary>Full detail</summary>

## What changed

One file, uncommitted in WORKING_DIRECTORY: `lib/galaxy_test/selenium/test_published_workflows.py` (+3/−2).

- `test_import_from_preview`: the new tab's message is checked with `self.assert_success_message(contains=...)` instead of a hand-written wait on `components._.messages.done` plus an assert. The tab is then captured as `public_workflow_preview_import_message`.
- `test_preview_import_requires_login`: captures `public_workflow_preview_anonymous`, which shows the preview with Import and Run greyed out.

Both hunks are test bodies and belong in the "Baseline tests" commit. They sit on lines the helper commit does not touch, so they apply to the baseline version of the file unchanged (it differs only in calling `_open_preview_of_workflow_1()`).

## Checked and left alone

| Process item | Finding |
| --- | --- |
| CSS/DOM selectors in test code | None in the added tests. They reach the page only through `navigation.yml` targets. The `get_attribute` reads in the anonymous test are attribute checks, not selectors. |
| Shared abstractions | `workflow_preview_open(name, tab=None)` serves the three preview tests and `test_workflow_management.py::test_view`. `_assert_one_new_copy` serves both import tests. `_import_workflow_to_run_form` serves both TRS run-form tests. |
| Sleeps | None in the added tests. The one `sleep_for` in `test_trs_import.py` (`_click_wizard_import_button`) is upstream code the branch does not touch, and it is commented. |
| Screenshots | Now four: `public_workflow_preview`, `public_workflow_run_before_import`, `public_workflow_preview_import_message`, `public_workflow_preview_anonymous`. The TRS run-form tests take none, for the reason given above. |
| Decorate the DOM | Only the Run button hook would help, and it is parked on the alt. |
| Client refactor | Not applicable: the branch targets `release_26.2`, not `dev`. |

## Test results

Playwright, against the worktree's Galaxy on :8090 with the prebuilt client, from WORKING_DIRECTORY, one run at a time:

```
GALAXY_TEST_SCREENSHOTS_DIRECTORY=$PWD/database/tmp/shots_polish database/tmp/e2e.sh run playwright \
  "lib/galaxy_test/selenium/test_published_workflows.py::TestPublishedWorkflowsGrid::test_import_from_preview" \
  > database/tmp/polish_a.log 2>&1 < /dev/null
```

`1 passed, 1 warning in 32.04s`

```
GALAXY_TEST_SCREENSHOTS_DIRECTORY=$PWD/database/tmp/shots_polish database/tmp/e2e.sh run playwright \
  lib/galaxy_test/selenium/test_published_workflows.py > database/tmp/polish_b.log 2>&1 < /dev/null
```

`4 passed, 1 warning in 61.44s`: `test_index`, `test_run_from_preview_and_import`, `test_import_from_preview`, `test_preview_import_requires_login`.

`.venv/bin/ruff check` and `.venv/bin/black --check` pass on the file.

The new screenshots are in `database/tmp/shots_polish/` in the worktree. I looked at both: the message page shows the green "has been imported" alert, and the anonymous preview shows Import and Run disabled. They are not copied into the branch directory's `screenshots/`.

## Not done

- Selenium backend: not run; it is not available on this host.
- The edits were run on the final tree only, not on the baseline commit alone.
- `test_trs_import.py` and `test_workflow_management.py::test_view` were not rerun; their code did not change.

</details>

Coordinator note: both edits are in the "Baseline tests" commit (`d4b6904c585`); the baseline form was run on its own and passes.
