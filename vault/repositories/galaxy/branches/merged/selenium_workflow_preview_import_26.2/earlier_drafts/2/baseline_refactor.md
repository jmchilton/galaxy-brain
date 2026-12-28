Run via Claude Fable 5.2 at default effort.

The five local commits were folded into two: a "Baseline tests" commit that passes on release_26.2 on its own, then the `workflow_preview_open` helper extraction on top. The final tree is unchanged.

## History

Before, on `origin/release_26.2` (6724495c325):

- `955b64b8ecc` Baseline tests for public workflow preview import and TRS run-form launch links
- `409b58cbde9` Add workflow_preview_open for opening a workflow's preview from a list tab
- `fcc813ba734` Make the public workflow import test safe to retry
- `6233b0f829c` Return the preview from workflow_preview_open; find TRS run-form imports by new id
- `1fcb2e2a39b` Use the workflow populator's index_ids in the TRS run-form helper

After:

- `d9dfd3dc717` Baseline tests for public workflow preview import and TRS run-form launch links
- `2e6ca8aac06` Add workflow_preview_open for opening a workflow's preview from a list tab

The old head is kept as the local branch `selenium_workflow_preview_import_26.2_pre_baseline_refactor` (1fcb2e2a39b). Nothing was pushed.

## What moved where

The baseline commit (`d9dfd3dc717`) touches only test code and three `navigation.yml` selectors, and uses only helpers release_26.2 already has (`_workflow_card_named`, `workflow_populator.index_ids`):

- `test_published_workflows.py`: the original baseline test, which opens the preview with the existing card helpers inline, plus the retry-safe change from `fcc813ba734` (record the user's workflow ids first, find the copy by new id).
- `test_trs_import.py`: the two `run_form=true` tests with `_import_workflow_to_run_form` in its final form (the test halves of `6233b0f829c` and `1fcb2e2a39b`).

The helper commit (`2e6ca8aac06`) is the refactor: `workflow_preview_open(name, tab=None)` in `navigates_galaxy.py`, returning the preview container (the helper half of `6233b0f829c`), and its two callers, the public workflow test and `test_workflow_management.py::test_view`.

The helper is not placed before the baseline tests. AGENTS.md asks that "Baseline tests" commits stay first so they can be split into their own PR, and the helper has no behavior of its own to pin down on the base.

## Verification

- `git diff 1fcb2e2a39b HEAD` is empty; both heads have tree `c4479515347`.
- Both commits carry the `Co-Authored-By` and `Claude-Session` trailers.
- `ruff check` passes on the two test files at the baseline commit.
- With `d9dfd3dc717` checked out detached, under Playwright against the running servers:
  - `bash database/tmp/e2e.sh run playwright lib/galaxy_test/selenium/test_published_workflows.py::TestPublishedWorkflowsGrid::test_run_from_preview_and_import`: 1 passed in 77s.
  - `bash database/tmp/e2e.sh run playwright test/integration_selenium/test_trs_import.py -k run_form`: 2 passed (`test_auto_import_by_trs_url_run_form`, `test_auto_import_by_trs_id_run_form`), 11 deselected, in 54s.
- Not rerun after the rewrite: the head commit's tests (`test_view`, and the public test through the helper). The head tree is byte-identical to `1fcb2e2a39b`, so earlier results for that tree still apply.
