---
upstream_base_branch: release_26.2
related_records: galaxy/issues_incubator/gtn_webhook_proxy_probe_always_passes
pr_title: "[26.2] Fix the GTN webhook's proxy check, which always passes since #22136"
pr: 25549
---
# Open the real GTN in tutorial mode when Galaxy doesn't proxy it

- [PR #25549](https://github.com/galaxyproject/galaxy/pull/25549)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/gtn_webhook_proxy_probe_26_2)

## Status

Head `bbc994e0150` on `release_26.2`: John reviewed `2aad4f84eab`, then had the admin doc change dropped before launching the PR open.

Draft [#25549](https://github.com/galaxyproject/galaxy/pull/25549) opened 2026-12-27.

CI is pending; fork CI passed on `2aad4f84eab` apart from macOS startup.

## Scope

The GTN webhook decides whether the server proxies `/training-material/` by checking for a 200. Since #22136 (26.2) Galaxy answers unknown paths with its own client page, so the check always passes and tutorial mode shows a second Galaxy saying "Page not found". The webhook now requests `/training-material/api/swagger.json` and requires JSON, and a failed request counts as "not proxied".

Browser tests under `test/integration_selenium`, where Galaxy is at the root URL, cover the proxied, unproxied and failed-probe cases; the proxied one is in a leading "Baseline tests" commit. The Selenium suite serves Galaxy under `/galaxypf`, where `/training-material/` is a real 404, so it cannot show the bug.

John approved this scope on 2026-12-27. The original one-commit branch is kept as [`gtn_webhook_proxy_probe_26_2_alt_original_scope`](alts/original_scope.md).

## Pull request

- [Description](pr_description.md)
- [Title options](pr_titles.md)
- [Labels](pr_tags.md)
- [Checklist](pr_checklist.md)
- [Polish debrief](polish_debrief.md)
