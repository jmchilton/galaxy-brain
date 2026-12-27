# Implementation debrief

**STATUS: READY.** The approved expansion is implemented, re-hardened and pushed to `jmchilton`: three commits on `release_26.2`, head `08e7595a4a6`. The second scope evaluation says keep the scope as it is. A polish run has been started.

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/gtn_webhook_proxy_probe_26_2/differential-review/snapshots/20261227T081554Z-hardening-08e7595a4a62.json
  hardening @ 08e7595a4a62 vs origin/release_26.2 (merge-base 6724495c3252)
  since 20261227T074852Z-implementation-be1951d96ecd:
    commits: 0 same, 0 rebased, 3 changed, 0 new, 0 dropped
    hunks:   5 carried, 3 changed, 2 new, 0 dropped
    changed b7287b8b84eb Baseline tests for tutorial mode with a proxied GTN (3 differing hunks)
    changed 87d5f769aeae Open the real GTN in tutorial mode when Galaxy doesn't proxy it (3 differing hunks)
    changed 08e7595a4a62 Fall back to the real GTN when the tutorial mode proxy check fails (1 differing hunk)
```

## The branch

| Commit | What it does |
| --- | --- |
| `b7287b8b84e` Baseline tests | A proxied-GTN browser test under `test/integration_selenium`, a `tutorial_mode` component in `navigation.yml`, and `tutorial_mode_activate()` / `tutorial_mode_embed()` on `NavigatesGalaxy`, with the older Selenium-suite test moved onto them. Does not touch the webhook and passes on `release_26.2`. |
| `87d5f769aea` The fix | `gtnIsProxied()` requests `/training-material/api/swagger.json` and requires a JSON content type, compared case-insensitively. Adds the unproxied test and updates `doc/source/admin/special_topics/gtn.md`. |
| `08e7595a4a6` The fallback | A rejected probe counts as "not proxied", and a second click while the probe is running no longer throws. Adds a test that aborts the probe request. |

## Decisions worth a look

- **The probe file changed from `api/topics.json` to `api/swagger.json`.** `topics.json` is only written by production GTN builds, so a locally built GTN would have lost click-to-run. `swagger.json` is a static file in the GTN repository that both kinds of build include, and it is smaller (20 KB against 86 KB). I read the GTN source for this and did not build the GTN.
- **All three new tests are Playwright-only.** They stub both GTN sites with `page.route()`, so nothing waits on the network. The integration_selenium CI job runs under Playwright, so they run there.
- **The probe is its own function.** `gtnIsProxied()` sits above `addIframe()`; the rest of `script.js` is untouched apart from the `showOverlay()` guard.
- **Declined:** parsing the media type instead of looking for "json" in the content type (no known source of a misleading header); `data-` attributes on the webhook's markup for the tests (the current selectors are unambiguous); a test for the second-click guard (it only removes a console error, and the framework has no page-error assertion).

## What was verified

Playwright, Galaxy at the root URL, final head, 2026-12-27:

| `script.js` from | proxied | unproxied | failed probe | Selenium-suite `test_activate_tutorial_mode` |
| --- | --- | --- | --- | --- |
| head | pass | pass | pass | pass |
| fix commit (no fallback) | pass | pass | fail | not run |
| `release_26.2` | pass | fail | fail | not run on this head; failed on the previous one |

- The unproxied test fails on the old webhook at its own assertion (the frame's `src` is Galaxy's `/training-material/`, not the public GTN).
- The `gtn` webhook loads under the integration_selenium driver: `test/functional/webhooks/gtn` is a symlink to the real webhook.
- `ruff`, `black` and `isort` are clean on the changed Python. mypy reports nothing new on the added lines; the whole-file run is noisy on this branch's base as well. `script.js` is outside the client's lint and format setup.

Not verified: fork CI on this head, and the tests under the Selenium backend (the new ones skip there; the older test's helper change was only run under Playwright).

## Hardening steps

| Step | Outcome |
| --- | --- |
| Brain research | [brain_research.md](brain_research.md); one research request queued on CI server setup and request interception in E2E tests. |
| Normal review | [Nothing serious](subagents/normal_review_rescope.md); five small points fixed. |
| Test challenges | [Tests held up](test_challenges_debrief.md); a shared helper and one screenshot added. |
| E2E polish | [Already on components and waits](polish_e2e_tests_debrief.md). |
| Performance | No debrief. The probe runs once per page when tutorial mode is first opened and now fetches 20 KB where `release_26.2` fetched 103 KB. |
| Codex review | [Two findings fixed, one declined](codex_review.md). |
| Thermo-nuclear review | [Three optional suggestions](thermo_nuclear_review.md), all applied. |
| Baseline refactor | [No change](baseline_refactor.md): the leading baseline commit already holds the behavior-preserving work. |
| Scope evaluation | [Keep as implemented](scope_evaluation.md). |
| Screenshots | [Four recorded](screenshot_debrief.md). |

First-round debriefs are in `earlier_drafts/1/`; the re-scope itself is described in [implementation_rescope_debrief.md](implementation_rescope_debrief.md).

## For the PR description

- This is a 26.2 regression: the client catch-all for unknown paths came in with #22136, which is not on `release_26.1`. No backport is needed.
- CI's Selenium and Playwright suites serve Galaxy under `/galaxypf` and cannot show the bug; the new tests are in integration_selenium for that reason.
