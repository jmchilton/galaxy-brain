# "Newer version available" badge is a no-op after a versions-menu switch

Found 2026-12-31 while writing E2E tests on branch `selenium_tool_form_tests` (dev at `e5a2d71a4f2`). Reproduced in a browser under Playwright with the test tool `multiple_versions` (versions 0.1, 0.1+galaxy6, 0.2).

## Steps

1. Open a tool with several versions from the tool panel. The URL is `/?tool_id=multiple_versions&version=latest` and the form shows 0.2.
2. From the versions menu (cubes icon) pick "Switch to 0.1". The form reloads for 0.1 and the header shows the "Newer version available" badge.
3. Click the badge.

Expected: the form switches to the latest version, as the badge's title ("Switch to the latest available tool version") says.
Actual: nothing happens. The form stays on 0.1 for as long as you wait (the test waited 90 s).

## Why

- `ToolForm.vue` `onChangeVersion` calls `requestTool(newVersion)`, which sets the local `currentVersion` and refetches the form. It does not touch the route, so the URL still says `version=latest`.
- `ToolCard.vue` `onNewerVersionClick` calls `routeToTool(props.id)` (`client/src/composables/route.ts`), which does `router.push("/?tool_id=<id>&version=latest")`.
- That is the route already showing, so the push changes nothing and the form is not reloaded.

The badge does work when the older version came from the route: on a rerun of a job that used an older version, clicking it loads the latest. `test_newer_version_badge_switches_to_latest` on the branch covers that path and deliberately avoids the broken one.

## Coverage today

`client/src/components/Tool/ToolCard.test.js` "shows newer version badge when latest version is not active and navigates to the latest alias" mocks the router and asserts the push, so it passes while the click does nothing in the app.

## Possible fixes (not evaluated in depth)

- Have the badge emit `onChangeVersion` with the latest version (ToolCard already knows `latestVersion`), the same path the versions menu uses.
- Or have the versions menu update the route's `version` query, so the URL reflects the shown version and the badge's push is a real navigation. This also makes a reload keep the picked version, which it does not today.

Once fixed, the E2E test can click the badge straight after `tool_form_select_version("0.1")`; a comment in the test marks the spot.
