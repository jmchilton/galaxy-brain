# Re-scope: test the preview's own Import button

On 2026-12-27 John accepted the scope evaluation's recommendation to expand. The branch now also tests importing a public workflow with the preview's Import button, and that test passes on `release_26.2` with no product change, so it shows no bug there.

## What changed

- **New test** `test_import_from_preview` in `lib/galaxy_test/selenium/test_published_workflows.py`. A second user opens the public workflow's preview and clicks Import. The button opens the legacy `/workflow/imp?id=` route in a new tab; the test checks that tab's message names the workflow and that exactly one new copy exists through the API.
- **Shared check** `_assert_one_new_copy`, used by both import tests.
- **Commits.** The test is in the "Baseline tests" commit (`f7f1179d41b`), which passes on its own; the helper commit (`0fcc89c5ecc`) switches both tests to `workflow_preview_open`.

The branch is 5 files, +92/−11 against `origin/release_26.2` (`6724495c325`). No client component changed.

## Original scope

The branch as first re-hardened is kept on the fork as `selenium_workflow_preview_import_26.2_alt_original_scope` (`2e6ca8aac06`); see [alts/original_scope.md](alts/original_scope.md).

## Review

A [normal review](subagents/normal_review_rescope.md) of the expansion found nothing serious. I took two low-severity notes: the message assertion names the workflow, and the baseline commit's click retries through list transitions.

## Local runs

Under Playwright, the three tests in `test_published_workflows.py` pass on the final tree and on the baseline commit alone. `test_view` and the two TRS run-form tests pass on the final tree.

These runs used a prebuilt client rather than this worktree's Vite server. The host was about 12 GB into swap, and Chromium dropped module requests from Vite with `ERR_INSUFFICIENT_RESOURCES`. The build came from a sibling worktree on the same `release_26.2` commit with an unrelated Tool Shed client change. The branch changes no client code, so the difference should not matter, but fork CI is the first run on the exact tree.

Hardening is rerun from scratch after this; see [implementation_debrief.md](implementation_debrief.md).
