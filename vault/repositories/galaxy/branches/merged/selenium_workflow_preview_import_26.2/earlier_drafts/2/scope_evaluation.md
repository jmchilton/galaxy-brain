Run via Claude Fable 5.2 at default effort.

Expand modestly: add one browser test that imports a public workflow with the preview's own Import button. Everything already on the branch should stay as it is; the addition is about a dozen lines of test code, uses a selector the branch already adds and a driver helper `release_26.2` already has, and needs no client change.

The branch's test waits for that Import button and screenshots it, then imports a different way, from the run form. The button is the more direct of the two ways a user imports a public workflow, it goes through the legacy `/workflow/imp` controller route, and nothing on 26.2 exercises that route in a browser or API test. That is the same kind of gap John framed this branch around. The other expansions considered need a client change or new infrastructure and are not recommended.

I have not written or run the proposed test, so it is unknown whether it passes on 26.2. If John would sooner land the branch as it stands, nothing in it depends on the addition.

Evaluated at `2e6ca8aac06` against `origin/release_26.2` (`6724495c325`): 5 files, 77 insertions, 11 deletions. That is under the 100-line threshold, so there is no "Possible Decompositions" section. The two commits are already the natural split, should one be wanted: the "Baseline tests" commit stands alone, and the `workflow_preview_open` helper commit depends on it.

## As implemented

`test_run_from_preview_and_import` has a second user open a public workflow's preview from the Public workflows tab, click Run, and import from the run form. Two `run_form=true` TRS launch-link tests (by TRS URL, by TRS id and version) check that the run page opens on the imported workflow and that the version in the link is the version imported. `workflow_preview_open(name, tab=None)` serves the new test and `test_workflow_management.py::test_view`.

| Pros | Cons |
| --- | --- |
| • Matches John's instruction: only tests and helpers 26.2 lacks, upstream's client code untouched. | • The TRS run-form tests check the URL, id and version, not a rendered form (Codex P1, left as known). |
| • No test duplicates #24618; each covers a path nothing on 26.2 checks (`isRun` reaching the redirect, link version equals imported version, preview Run link, run-form import button). | • The preview Run button is found by its href, not a test hook. |
| • Tests-only, so low risk on a release branch and nothing to conflict with further TRS client work. | • The preview's Import button is only waited for, never clicked. |
| • All three tests pass on 26.2 under Playwright; none shows a bug. | • Selenium backend not run on this host. |

The third con is the reason for the recommendation.

## Expand: click the preview's Import button (recommended)

Add a test that imports straight from the preview with the Import button, which is the other way a user imports a public workflow. The button is an `<a target="_blank">` to the legacy `/workflow/imp?id=` controller route, and no browser or API test on 26.2 exercises that route.

| Pros | Cons |
| --- | --- |
| • Covers a real, untested user path on the component the branch already drives. | • Not yet written or run; a new-tab flow may need a retry or two to settle under Playwright. |
| • `preview_import_button` is already added, and `visit_new_window()` exists on both backends in 26.2 (`test_workflow_management.py::test_view` uses it). | • The route imports on a GET and answers with a legacy message page, so the only stable assertion is the new copy through the API. |
| • Test-only, about a dozen lines, shares the class's setup and the retry-safe "new workflow ids" check. | • A second import of the same workflow by the same user in one class; the id-snapshot check already allows for that. |

<details>
No review raised this; it comes from reading `WorkflowPublishedButtons.vue`. The Import button is an `<a target="_blank">` to `/workflow/imp?id=`, shown to a logged-in user who does not own the workflow. Sketch: log in as user 2, snapshot workflow ids, `workflow_preview_open(name_1, tab=published_tab)`, click `preview_import_button`, enter `visit_new_window()`, then wait through the API for exactly one new workflow whose name contains `name_1`. It belongs in the "Baseline tests" commit, with the helper commit switching it to `workflow_preview_open` as it does for the existing test.

If it fails on 26.2, that is a bug in a visible button and should be reported, not worked around.

Two neighbours are not part of the recommendation. `WorkflowDisplay.vue` (workflows embedded in pages) and the published workflow page use the same link, and `workflow_show.import_link` has no test using it; those are other pages and a separate batch. The anonymous state of the buttons (disabled, "Log in to ..." titles) is render logic a component unit test would cover more cheaply, and `WorkflowPublishedButtons.vue` has no unit test today.
</details>

## Expand: `data-description` hook on the preview Run button

Take the alt branch's commit (`selenium_workflow_preview_import_26.2_alt_run_button_hook`, `312b88d198e`): one attribute on the Run button in `WorkflowPublishedButtons.vue`, and the selector points at it instead of the href. Raised by E2E polish and the thermo-nuclear review.

| Pros | Cons |
| --- | --- |
| • Sturdier selector, consistent with the Import button beside it. | • A client component change, which John excluded when he re-scoped the branch. |
| • One line, no behavior change; passes under Playwright. | • The href selector is scoped to the modal and the test asserts the run URL on the next line, so a route change fails loudly anyway. |

Already parked as an alt for John to take or leave. It does not change what is tested.

## Expand: TRS run-form tests assert a rendered form

Make the two TRS tests wait for the run form itself. Raised by the Codex review (P1). The Dockstore workflow's tools are not installed on test servers, so this needs a TRS-served workflow built from local tools, meaning a local TRS fixture.

| Pros | Cons |
| --- | --- |
| • Closes the one confirmed gap in the kept tests. | • A local registry fixture (discovery, versions, files) is new infrastructure with its own upkeep. |
| • Would also remove the dependence on live registries. | • The October evaluation already set it aside; nothing has changed since. |
| | • The public workflow test already covers a rendered run form with its import button. |

## Expand: WorkflowHub `run_form` cases

Add `run_form=true` tests against WorkflowHub. The rebase dropped one as a duplicate.

| Pros | Cons |
| --- | --- |
| • Symmetric registry matrix. | • Same client code path as the Dockstore cases (`isRun` to the redirect); no new behavior covered. |
| | • More live-registry requests and runtime. |

## Contract: drop the TRS run-form tests

Leave only the public workflow test and the helper, on the grounds that #24618 owns TRS coverage now.

| Pros | Cons |
| --- | --- |
| • One theme, about 50 lines. | • Loses the only checks that `run_form=true` reaches the redirect and that the link's version is what gets imported. |
| • No live-registry dependence added. | • Test challenges found neither test duplicates #24618. |

## Not reconsidered

The target (`release_26.2`) and the "missing tests" framing are John's decisions of 2026-12-26. The client fixes, the non-click rewrite of the four launch-link tests, the `trs_version_id` spelling test and the wizard sleep removal were dropped in the rebase because #24618 covers them or they are unrelated; none should come back.
