# Debrief

Recommendation: post.

## Reproduced

| Where | Tool | Result |
| --- | --- | --- |
| usegalaxy.org (26.2.rc1), anonymous browser, 2026-12-31 | Samtools depth, 1.22+galaxy1 to 1.21+galaxy0 | first badge click works; after switching to the same old version again, the click sends no request and the form stays (10 s wait) |
| `dev` at e5a2d71a4f2, E2E run on `selenium_tool_form_tests` (from [`raw.md`](raw.md), not rerun here) | `multiple_versions` | first click does nothing (90 s wait) |

`ToolCard.vue`'s badge handler and `route.ts` are the same on `release_26.2` and `dev`. `release_26.1` doesn't have the badge.

## What changed from the raw draft

The raw draft says the badge never works after a versions-menu switch. That holds for plain ids only. A Tool Shed id contains the version, so the first click changes the URL and works. The proposal covers both cases.

## Not verified

- The workflow editor uses the same `ToolCard`, so its badge should navigate out of the editor. This is from reading the code; the proposal marks it so. Issue 22534's plan has the same unverified note.
- On test.galaxyproject.org (27.0.dev0) the script's pick from the versions menu didn't switch RNA STAR or Samtools flagstat. The cause wasn't looked into; it may be the script.

## Review

One round. It added the workflow editor effect to the proposed approach, named the form state a URL change would lose, and explained the `force` option. It found no duplicate or open fix. #14586 has a similar title but is about the admin tool list.

## Labels

`kind/bug` and `area/UI-UX`; both exist on GitHub.
