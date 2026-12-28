# Implementation debrief: selenium_workflow_preview_import_26.2

STATUS: READY. The scope is expanded as John asked on 2026-12-27, re-hardened and pushed at `d7af0650dd1`. No test on the branch shows a bug in `release_26.2`.

## What the branch is

Tests and test helpers only, on `origin/release_26.2` (`6724495c325`): 5 files, +106/−11, two commits.

- `d4b6904c585` **Baseline tests.** It passes on its own.
  - A second user previews a public workflow and imports it with the preview's Import button (new tab, legacy `/workflow/imp` route).
  - The same user imports from the run form the preview's Run button opens.
  - An anonymous visitor sees the Import button disabled with a "Log in" title.
  - Two `run_form=true` TRS launch links (by TRS URL, and by TRS id and version) open the run page of the workflow they import, with the requested tool and version recorded.
- `d7af0650dd1` **`workflow_preview_open(name, tab=None)`**, used by the three preview tests and `test_workflow_management.py::test_view`.

## Choices in this round

- **Expansion.** `test_import_from_preview` is the test the first scope evaluation recommended. See [implementation_rescope_debrief.md](implementation_rescope_debrief.md); the earlier scope is kept as an [alt branch](alts/original_scope.md).
- **Test challenge** added `test_preview_import_requires_login`. [Debrief](test_challenges_debrief.md).
- **E2E polish** moved the message check to `assert_success_message` and added two screenshots. [Debrief](polish_e2e_tests_debrief.md).
- **Codex review**: the TRS tests now also check the imported TRS tool id, and the two logged-in import tests share a setup helper. Its P1, that the TRS tests do not assert a rendered run form, stays a known limit: the Dockstore workflow's tools are not installed on test servers. [Debrief](codex_review.md).
- **Thermo-nuclear review** and **baseline refactor**: no changes. [Review](thermo_nuclear_review.md), [refactor](baseline_refactor.md).
- **Scope evaluation**: keep as implemented. [Report](scope_evaluation.md).
- A client test hook for the preview's Run button stays parked as an [alt](alts/run_button_hook.md), since John excluded client changes.

## Validation

- **Playwright, final tree:** the four tests in `test_published_workflows.py`, `test_view` and the two TRS run-form tests pass.
- **Playwright, baseline commit alone:** the four tests in `test_published_workflows.py` pass. The TRS file is the same in both commits.
- **Static checks:** `make format` leaves all files unchanged. mypy on the four touched files reports 876 errors against 868 on the base; the eight new ones are "missing annotation" notes on new test functions, the same kind the files already have.
- **Screenshots:** four, described in [screenshot_debrief.md](screenshot_debrief.md).

Not run:

- **Selenium backend.** This host has no Chrome. Fork CI is the first Selenium run.
- **The exact client.** The host was about 12 GB into swap and Chromium dropped module requests from the Vite dev server (`ERR_INSUFFICIENT_RESOURCES`). Local runs instead used a client built in a sibling worktree on the same `release_26.2` commit, which carries an unrelated Tool Shed client change. The branch changes no client code. Fork CI is the first run on the exact tree.
- **The existing TRS and WorkflowHub tests** in `test_trs_import.py`; the branch does not change them.

## Snapshot

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/selenium_workflow_preview_import_26.2/differential-review/snapshots/20261227T043438Z-hardening-d7af0650dd15.json
  hardening @ d7af0650dd15 vs origin/release_26.2 (merge-base 6724495c3252)
  since 20261226T230425Z-hardening-2e6ca8aac064:
    commits: 0 same, 0 rebased, 2 changed, 0 new, 0 dropped
    hunks:   5 carried, 2 changed, 0 new, 0 dropped
    changed d4b6904c5853 Baseline tests for public workflow preview import and TRS run-form launch links (3 differing hunks)
    changed d7af0650dd15 Add workflow_preview_open for opening a workflow's preview from a list tab (2 differing hunks)
```

## Next

Polish is started as a separate `gx_branches` run. No PR is open and nothing was posted to GitHub.
