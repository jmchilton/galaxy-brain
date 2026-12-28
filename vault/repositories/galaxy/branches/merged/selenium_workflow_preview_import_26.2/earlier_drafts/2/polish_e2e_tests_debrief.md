Run via Claude Fable 5.2 at default effort.

Coordinator: not acted on. The one proposed change, a `data-description` hook on the preview's Run button, is a client component change, and this branch keeps upstream's client code; it is parked as [an alt branch](alts/run_button_hook.md). Nothing else needed polishing.

Not acted on:

- Run button `data-description` hook: kept off the working branch, which still selects the button by href.
- Selenium backend run: not available on this host.

## Details


The published workflow preview's Run button now carries `data-description="workflow run"` and the test finds it by that instead of by its href; nothing else in the branch's E2E tests needed polishing.

## What changed

Commit `312b88d198e` (on top of `fcc813ba734`):

- `client/src/components/Workflow/Published/WorkflowPublishedButtons.vue`: the Run button gets `data-description="workflow run"`, matching the `data-description="workflow import"` on the Import button beside it.
- `client/src/utils/navigation/navigation.yml`: `workflows.preview_run_button` changes from `.workflow-card-preview-modal a[href*="/workflows/run?id="]` to `.workflow-card-preview-modal [data-description="workflow run"]`.

This is the branch's only client change. It adds a test hook and changes no behavior. It sits in its own commit, so it can be dropped if John wants the branch to stay tests-only; the href selector also passed.

## Checked and left alone

| Process item | Finding |
| --- | --- |
| CSS/DOM selectors in test code | None. Both test files reach the page only through `navigation.yml` components. |
| Shared abstractions | `workflow_preview_open(name, tab=None)` already serves the new public test and `test_workflow_management.py::test_view`. The two TRS run-form tests share `_import_workflow_to_run_form`. |
| Sleeps | The added tests have none. The one `sleep_for` in `test_trs_import.py` (`_click_wizard_import_button`) is upstream code the branch doesn't touch, and it is commented. |
| Screenshots | `test_run_from_preview_and_import` captures `public_workflow_preview` and `public_workflow_run_before_import`. |
| Client refactor | Not applicable: the branch targets `release_26.2`, not `dev`. |

The TRS run-form tests wait for the URL path to end in `/workflows/run` and then assert through the API. I left that wait and added no screenshot. The imported Dockstore workflow needs tools the test server doesn't have, so the run page probably shows the "Workflow cannot be executed" alert, which has no test hook and would make a poor screenshot. I did not check what the page shows.

## Test results

Playwright, against the worktree's running Galaxy (:8091) and Vite (:5181), from WORKING_DIRECTORY:

```
export TMPDIR=$PWD/database/tmp
GALAXY_TEST_SCREENSHOTS_DIRECTORY=$PWD/database/tmp/shots bash database/tmp/e2e.sh run playwright \
  "lib/galaxy_test/selenium/test_published_workflows.py::TestPublishedWorkflowsGrid::test_run_from_preview_and_import" \
  > database/tmp/polish2.log 2>&1 < /dev/null
```

- Second run: `1 passed in 103.95s` (`database/tmp/polish2.log`), with the new attribute and selector.
- First run (`database/tmp/polish1.log`): errored in `setup_shared_state` with a 502 from `POST /api/workflows/upload`. Gunicorn had killed the Galaxy worker for a 30 s timeout at 22:45:05 (`WORKER TIMEOUT` in `.venv/e2e-galaxy.log`) and the worker was still loading tools. This is host load, not the branch; the arbiter restarted the worker on its own and the retry passed.

No other test's code changed, so nothing else was rerun.

## Not done

- Selenium backend: not run. Selenium is not available on this host.
- No client lint or vitest run for the one-attribute Vue change. `WorkflowPublishedButtons.vue` has no unit test.
- Commit `312b88d198e` ends with the `Co-Authored-By` line only. It lacks the `Claude-Session` trailer that `fcc813ba734` has; I did not amend it.
