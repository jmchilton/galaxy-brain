Run via Claude Fable 5.2 at default effort.

Keep the scope as implemented. The expansion John approved on 2026-12-27 is in, the branch now tests both ways a user imports a public workflow from the preview plus the anonymous state of the Import button, and nothing important is missing for a tests-only change on `release_26.2`. The remaining ideas are either small follow-ups, client changes John excluded, or new infrastructure; none is worth another round trip, and the branch should go on to polish.

Evaluated at `d7af0650dd1` against `origin/release_26.2`: 5 files, 106 insertions, 11 deletions, two commits. No client component changes; the only client file touched is `navigation.yml` (three selectors).

## Possible Decompositions

This is for John to decide later; no split is recommended here.

**By commit (the split the branch already has).**

1. "Baseline tests" (`d4b6904c585`): the three public workflow preview tests, the two TRS `run_form=true` tests, three selectors. Stands alone and passes on `release_26.2`.
2. `workflow_preview_open` helper (`d7af0650dd1`): the helper in `navigates_galaxy.py`, the `tab` parameter on `_workflow_card_action`, and the switch of the preview tests and `test_workflow_management.py::test_view` to it. Depends on 1.

**By theme.** The two themes share no code, so they could land in either order.

1. Public workflow preview: `test_published_workflows.py`, the `workflows.preview_*` and `workflow_run.import_button` selectors, `workflow_preview_open` and the `test_view` change. About 75 lines.
2. TRS run-form launch links: the two tests and `_import_workflow_to_run_form` in `test/integration_selenium/test_trs_import.py`. About 30 lines, no selectors or helpers. This half depends on live dockstore.org, so splitting it off would keep registry flakiness away from the preview tests.

## As implemented (recommended)

A second user opens a public workflow's preview from the Public workflows tab and imports it two ways: Run, then the run form's import button (`test_run_from_preview_and_import`), and the preview's own Import button, which opens the legacy `/workflow/imp` route in a new tab (`test_import_from_preview`). `test_preview_import_requires_login` checks an anonymous visitor sees Import disabled with a login hint. Two `run_form=true` TRS launch-link tests check the run page opens on the imported workflow with the linked tool id and version. `workflow_preview_open(name, tab=None)` serves all three preview tests and `test_view`.

| Pros | Cons |
| --- | --- |
| • Matches John's framing: tests and helpers `release_26.2` lacks, upstream's client code untouched. | • The TRS run-form tests check URL, id and metadata, not a rendered form (Codex P1, known limit). |
| • Covers both import paths from the preview, and the only browser coverage of `/workflow/imp`. | • The preview Run button is found by its href, not a test hook. |
| • No test duplicates #24618. | • The owner's view of the preview (Edit in place of Import) and the anonymous Run button are not asserted. |
| • All tests pass on 26.2 under Playwright; none shows a product bug. | • Selenium backend not run on this host; fork CI is the first run on the exact tree. |

<details>
The third con is the nearest thing to a gap. It is covered below as two follow-ups; both are render conditions of one small component, and neither is a path a user takes to import or run a workflow, which is what the branch is about.
</details>

## Follow-up: owner sees Edit, not Import

One assertion that a workflow's owner sees the Edit button in the preview and no Import button. Raised by the test-challenge step, which suggested `test_workflow_management.py::test_view` as its home.

| Pros | Cons |
| --- | --- |
| • One or two lines; completes the three viewer states (owner, other user, anonymous). | • Asserting Import is absent needs a new selector or `assert_absent` on a modal that is still rendering. |
| • `test_view` already opens the owner's preview through the helper. | • Touches lines the helper commit rewrites, so it complicates the baseline-first commit order. |
| | • Render logic; a component unit test covers it more cheaply (next section). |

Not needed for this branch. If John wants it, it can be added during polish without changing the branch's shape.

## Follow-up: unit test for `WorkflowPublishedButtons.vue`

A vitest file for the component covering owner, non-owner, anonymous, deleted and `embed` states. The component has no unit test on 26.2 or in the branch.

| Pros | Cons |
| --- | --- |
| • Covers every button state, including the anonymous Run button and owner Edit, in milliseconds. | • A different kind of test from the rest of the branch, and a new test file, so it needs its own baseline commit. |
| • Makes the two browser-level gaps above moot. | • Nothing suggests these states are broken; better done on `dev`, not as a release-branch fix. |

A reasonable separate PR. It is the better answer to the "anonymous Run button" note from E2E polish than another browser assertion against an href selector that may not match a disabled button.

## Follow-up: the same Import link on other pages

Test the Import link on the published workflow page (`/published/workflow?id=`) and on workflows embedded in pages (`WorkflowDisplay.vue`). `workflow_show.import_link` exists in `navigation.yml` and no test uses it.

| Pros | Cons |
| --- | --- |
| • Same untested link, two more places users meet it. | • Different pages with their own setup; the embedded case needs a page with a workflow directive. |
| • The published page reuses `WorkflowPublishedButtons.vue`, so the test would be short. | • The route itself is now covered by `test_import_from_preview`; these add entry points, not behaviour. |

The previous evaluation set this aside as a separate batch, and the new test weakens the case further.

## Expand: `data-description` hook on the preview Run button

Take the parked alt (`selenium_workflow_preview_import_26.2_alt_run_button_hook`): one attribute on the Run button and the selector points at it. Raised by E2E polish and the thermo-nuclear review (finding 4).

| Pros | Cons |
| --- | --- |
| • Sturdier selector, consistent with the Import button beside it. | • A client component change, which John excluded. |
| • One line, no behaviour change. | • The href selector is scoped to the modal and the test asserts the run URL next, so a route change fails loudly. |

Unchanged from the last evaluation: parked for John to take or leave. Not recommended.

## Expand: TRS run-form tests assert a rendered form

Make the two TRS tests wait for the run form itself (Codex P1, raised in both rounds). The Dockstore workflow's tools are not installed on test servers, so this needs a TRS-served workflow built from local tools, meaning a local TRS fixture.

| Pros | Cons |
| --- | --- |
| • Closes the one confirmed limit in the branch's tests. | • New fixture infrastructure with its own upkeep; far larger than the branch. |
| • Would remove the dependence on live registries. | • The public workflow test already asserts a rendered run form. |

Worth its own issue on `dev` if TRS tests keep flaking on registry availability. Not for this branch.

## Follow-up: helper tidy-ups from the reviews

Two helper changes the reviews mentioned: give `workflow_index_open` the `tab` parameter and fold the three tab-opening helpers into it (thermo-nuclear finding 1), and teach the Selenium backend's `assert_disabled` about `aria-disabled` (E2E polish).

| Pros | Cons |
| --- | --- |
| • Each removes a small inconsistency in the driver helpers. | • The first edits a helper with about 50 call sites; the second cannot be tested on this host. |
| | • Refactors of shared test infrastructure belong on `dev`, not in a release-branch test backfill. |

## Expand: WorkflowHub `run_form` cases

Add `run_form=true` tests against WorkflowHub.

| Pros | Cons |
| --- | --- |
| • Symmetric registry matrix. | • Same client code path as the Dockstore cases; no new behaviour covered. |
| | • More live-registry requests and runtime. |

## Contract: drop the TRS run-form tests or the anonymous test

Leave only the public workflow import tests and the helper.

| Pros | Cons |
| --- | --- |
| • One theme, no live-registry dependence added. | • Loses the only checks that `run_form=true` reaches the run page and that the link's tool and version are what gets imported. |
| • Slightly smaller. | • The anonymous test is seven lines, passes, and covers the one place an anonymous visitor meets the button. |

Not recommended. If the TRS half is a concern, the theme split above separates it without dropping it.

## Not reconsidered

- **Target `release_26.2`** and the framing that missing tests count as a bug (John, 2026-12-26).
- **Tests and helpers only, upstream's client code.** The client fixes and the tests #24618 already covers were dropped in the rebase and stay dropped.
- **The expansion to the preview's Import button** (John, 2026-12-27), now implemented as `test_import_from_preview`. The pre-expansion branch is kept as the `original_scope` alt.
