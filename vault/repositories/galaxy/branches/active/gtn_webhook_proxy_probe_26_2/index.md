---
upstream_base_branch: release_26.2
related_records: galaxy/issues_incubator/gtn_webhook_proxy_probe_always_passes
---
# Open the real GTN in tutorial mode when Galaxy doesn't proxy it

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:gtn_webhook_proxy_probe_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/gtn_webhook_proxy_probe_26_2)

## Status

Blocked on a scope decision: hardening stopped 2026-12-27 because the [scope evaluation](scope_evaluation.md) recommends adding a CI-visible test, a `.catch` on the probe and a doc update; see the [debrief](implementation_debrief.md). Head is still `3e8ca7e2c30`, 1 commit; not polished.

No PR.

Fork CI has three unrelated reds: tool framework (503s from raw.githubusercontent.com), integration (503 installing uv, before any test ran) and macOS startup (no runner).

## Scope

The GTN webhook decides whether the server proxies `/training-material/` by checking for a 200. Galaxy answers unknown paths with its own client page, so the check always passes and tutorial mode shows a blank frame. The webhook now requests `/training-material/api/topics.json` and requires JSON.

CI can't show the bug. It serves Galaxy under `/galaxypf`, so `/training-material/` is a real 404 there and `test_activate_tutorial_mode` passes with or without the fix. With Galaxy at the root URL it failed on the old webhook and passed on this one (local, Playwright, 26.2 client, 2026-12-26).
