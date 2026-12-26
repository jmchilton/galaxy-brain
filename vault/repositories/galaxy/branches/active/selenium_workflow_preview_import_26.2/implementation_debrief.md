BLOCKED on a scope decision: the branch is rebased onto `release_26.2`, re-hardened and pushed at `2e6ca8aac06`, but the scope evaluation recommends one more test, so polish was not started.

## Decision for John

The [scope evaluation](scope_evaluation.md) recommends adding a browser test that imports a public workflow with the preview's own Import button. The current test waits for that button and screenshots it, then imports from the run form instead. The button goes through the legacy `/workflow/imp` route, which nothing on 26.2 exercises. The test is about a dozen lines, needs no client change, and has not been written or run, so it is unknown whether it passes on 26.2.

- **Add it**: write it into the "Baseline tests" commit, run it, rerun the test challenge and E2E polish for it, then launch polish.
- **Land as is**: nothing on the branch depends on the addition; launch polish at `2e6ca8aac06`.

## What the rebase kept and dropped

#24618 landed both TRS launch-link fixes with unit tests, and its browser tests now auto-import without a click. The branch takes upstream's client code unchanged and is tests and helpers only: 5 files, 77 insertions, 11 deletions.

Kept, in two commits:

- `d9dfd3dc717` Baseline tests. A second user opens a public workflow's preview from the Public workflows tab, clicks Run, and imports a copy from the run form. Two `run_form=true` TRS launch links, by TRS URL and by TRS id with `trs_version`, open the run page of the workflow they import with the requested version recorded.
- `2e6ca8aac06` `workflow_preview_open(name, tab=None)`, used by the public test and `test_workflow_management.py::test_view`.

Dropped as covered by #24618 or outside the missing-tests framing:

- Both client changes (`TrsUrlImport.vue`, `WorkflowImport.vue`).
- The no-click rewrite of the four existing launch-link tests.
- The `trs_version_id` run-form test: `trsImportQuery.test.ts` covers that spelling.
- The WorkflowHub run-form test: same client path as the Dockstore one.
- The wizard sleep removal and the version assertion on the four existing tests.

No kept test shows a bug in `release_26.2`; all pass on it without product changes.

## Hardening

- [Test challenges](test_challenges_debrief.md): all three tests confirmed as not duplicating #24618; the public test was made safe for CI's retry.
- [E2E polish](polish_e2e_tests_debrief.md): its one proposal, a `data-description` hook on the preview's Run button, is a client change and is parked as [an alt branch](alts/run_button_hook.md).
- [Codex review](codex_review.md): two fixes taken. Left as a known limit: the TRS run-form tests check the run URL, workflow id and version, not a rendered form, because the Dockstore workflow's tools are not installed on test servers.
- [Code quality review](thermo_nuclear_review.md): one duplication removed.
- [Baseline refactor](baseline_refactor.md): fixups folded into the two commits; the baseline commit passes alone.
- Performance challenge: not applicable.

## Validation

- Playwright, on the final tree: the public preview test, `test_view`, and both TRS run-form tests pass. `test_index`, `test_import_workflow_by_url_dockstore` and `test_auto_import_by_trs_url_dockstore` passed on the first rebased head and their code has not changed since.
- Selenium backend: not run; this host has no Chrome set up. October's Selenium results were for the pre-rebase code.
- WorkflowHub launch-link tests were not rerun; the branch does not change them.
- `make format` left all 2,908 files unchanged. mypy on the four touched Python files reports 873 errors against 868 on the base; the five new ones are "missing annotation" notes on new test functions, the same kind every function in those files already gets.
- Screenshots step: not run, since hardening stops at the scope recommendation. The two images from the passing run are in `screenshots/`.
- Local runs needed a longer Playwright navigation timeout because this host was at load 25 to 40; that was a local plugin, not branch code.

## Remaining after the decision

Screenshots debrief, a Selenium-backend run (fork CI covers it), and polish. Earlier reviews still apply if the branch lands as is. The old head `ef7bf72fdea9` is on the fork as `selenium_workflow_preview_import_26.2_backup_20261226`.

```text
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/selenium_workflow_preview_import_26.2/differential-review/snapshots/20261226T223823Z-implementation-409b58cbde96.json
  implementation @ 409b58cbde96 vs origin/release_26.2 (merge-base 6724495c3252)
  first snapshot: 2 commits, 5 files, 7 hunks
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/selenium_workflow_preview_import_26.2/differential-review/snapshots/20261226T230425Z-hardening-2e6ca8aac064.json
  hardening @ 2e6ca8aac064 vs origin/release_26.2 (merge-base 6724495c3252)
  since 20261226T223823Z-implementation-409b58cbde96:
    commits: 0 same, 0 rebased, 2 changed, 0 new, 0 dropped
    hunks:   3 carried, 4 changed, 0 new, 0 dropped
    changed d9dfd3dc717b Baseline tests for public workflow preview import and TRS run-form launch links (2 differing hunks)
    changed 2e6ca8aac064 Add workflow_preview_open for opening a workflow's preview from a list tab (2 differing hunks)
```
