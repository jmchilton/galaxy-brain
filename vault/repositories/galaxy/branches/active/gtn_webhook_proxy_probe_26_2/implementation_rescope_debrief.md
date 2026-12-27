# Re-scope debrief

John approved the expansion from the first [scope evaluation](earlier_drafts/1/scope_evaluation.md) on 2026-12-27. The branch went from one commit to three on `release_26.2`, and the original commit is kept as [`gtn_webhook_proxy_probe_26_2_alt_original_scope`](alts/original_scope.md).

```
exists /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/gtn_webhook_proxy_probe_26_2/differential-review/snapshots/20261227T074852Z-implementation-be1951d96ecd.json
  implementation @ be1951d96ecd vs origin/release_26.2 (merge-base 6724495c3252)
  since 20261227T052318Z-hardening-3e8ca7e2c30f:
    commits: 0 same, 0 rebased, 0 changed, 3 new, 1 dropped
    hunks:   0 carried, 1 changed, 7 new, 0 dropped
    new     2e5010e90769 Baseline tests for tutorial mode with a proxied GTN
    new     c65747af25c5 Open the real GTN in tutorial mode when Galaxy doesn't proxy it
    new     be1951d96ecd Fall back to the real GTN when the tutorial mode proxy check fails
```

## The probe target changed

The original commit probed `/training-material/api/topics.json`. That file is written by the GTN's API generator, which only runs when the site is built with `JEKYLL_ENV=production`; the GTN's `make serve` and `make build` default to `development`. A locally built GTN would have been treated as unproxied and lost click-to-run.

The branch now probes `/training-material/api/swagger.json`. It is a static file in the GTN repository (since 2021), `_config.yml` does not exclude `api/`, and the production generator rewrites the same path, so both kinds of build have it. It is 20 KB against 86 KB for `topics.json`. usegalaxy.org, test.galaxyproject.org and the GTN itself serve it as `application/json`. I read the GTN source for this and did not build the GTN locally.

## What was added

1. **Baseline tests** (first commit). `test/integration_selenium/test_tutorial_mode.py` opens tutorial mode with a stubbed GTN behind `/training-material/` and runs a tool from it. It passes on the base webhook. The commit also adds a `tutorial_mode` component to `navigation.yml` and moves `tutorial_mode_activate` and the older Selenium-suite test onto it.
2. **The fix** (second commit). The new probe, a case-insensitive content-type check, the unproxied test, and the admin doc.
3. **The fallback** (third commit). A rejected probe counts as "not proxied", a second click during the probe no longer throws, and a test aborts the probe request to show it.

## What the browser runs showed

All with Playwright, Galaxy at the root URL, 2026-12-27:

| `script.js` from | proxied | unproxied | failed probe | Selenium-suite `test_activate_tutorial_mode` |
| --- | --- | --- | --- | --- |
| head | pass | pass | pass | pass |
| second commit (no fallback) | pass | pass | fail | not run |
| `release_26.2` | pass | fail | fail | fail |

The unproxied test fails on the old webhook at its own assertion: the frame's `src` is `/training-material/?…` and not the public GTN. The failed-probe test times out waiting for the overlay.

The `gtn` webhook does load under the integration_selenium driver: `test/functional/webhooks/gtn` is a symlink to the real webhook, and the tests above ran against it.

## Reviews

The [normal review](subagents/normal_review_rescope.md) found nothing serious; five small points were fixed. A second [Codex review](codex_review.md) found that the proxied stub answered any `.json` path, which would have hidden a mistyped probe URL; fixed.
