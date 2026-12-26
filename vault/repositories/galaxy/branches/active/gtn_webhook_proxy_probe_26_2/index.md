---
upstream_base_branch: release_26.2
related_records: galaxy/issues_incubator/gtn_webhook_proxy_probe_always_passes
---
# Open the real GTN in tutorial mode when Galaxy doesn't proxy it

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:gtn_webhook_proxy_probe_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/gtn_webhook_proxy_probe_26_2)

## Status

Extracted from `galaxy_ui_driver` onto `release_26.2` 2026-12-26: 1 commit, head `3e8ca7e2c30`; not yet hardened or polished.

No PR.

CI pending.

## Scope

The GTN webhook decides whether the server proxies `/training-material/` by checking for a 200. Galaxy answers unknown paths with its own client page, so the check always passes and tutorial mode shows a blank frame. The webhook now requests `/training-material/api/topics.json` and requires JSON.

CI can't show the bug. It serves Galaxy under `/galaxypf`, so `/training-material/` is a real 404 there and `test_activate_tutorial_mode` passes with or without the fix. The test fails without the fix only when Galaxy is at the root URL. It passed on `galaxy_ui_driver`'s old 26.2 base; it has not been rerun on this branch.
