# "Newer version available" badge does nothing after switching to an older version from the versions menu

Clicking a tool form's "Newer version available" badge can do nothing when the older version was picked from the form's versions menu.

The badge's tooltip promises "Switch to the latest available tool version". Instead the form stays on the old version, with no request sent and no error shown.

| Tool | First switch to an older version, then click the badge | Second time, same older version |
| --- | --- | --- |
| Tool with a plain id (`multiple_versions`) | ❌ nothing happens | not tried |
| Tool Shed tool (Samtools depth) | ✅ switches to the latest | ❌ nothing happens |

**To reproduce with a Tool Shed tool** (seen on usegalaxy.org, 26.2.rc1, without logging in):

1. Open Samtools depth. The form shows 1.22+galaxy1.
2. In the versions menu (cubes icon), pick "Switch to 1.21+galaxy0", then click the badge. The form goes back to 1.22+galaxy1.
3. Pick "Switch to 1.21+galaxy0" again, then click the badge again. The form stays on 1.21+galaxy0.

**To reproduce with a plain id** (seen on `dev`): open the test tool `multiple_versions` from the tool panel, pick "Switch to 0.1" and click the badge. The form stays on 0.1.

<details><summary>Why it happens</summary>

- The versions menu reloads the form in place (`onChangeVersion` in `ToolForm.vue`) and leaves the URL alone.
- The badge (`onNewerVersionClick` in `ToolCard.vue`) navigates to `/?tool_id=<id of the version shown>&version=latest`.
- When that is already the URL, the navigation changes nothing and the form isn't reloaded.

A plain id is the same for every version, so opening the tool from the tool panel is enough to be at that URL. A Tool Shed id contains the version, so the first click does change the URL, to the *old* version's id with `version=latest`. The second click goes to that same URL.

The unit test in `ToolCard.test.js` checks only where the badge navigates, so it passes.

</details>

## Context

The badge was added in 🔀 #23046. Bug discovered while working on 🌿[selenium_tool_form_tests](https://github.com/jmchilton/galaxy/tree/selenium_tool_form_tests), which adds E2E tests for the tool form.

## Proposed Approach

Have the badge switch versions the way the versions menu does, instead of navigating.

<details><summary>Details</summary>

`ToolCard.vue` already knows the latest version and already emits `onChangeVersion` for the menu, so the badge can emit the same event with the latest version. An E2E test can then click the badge right after switching versions from the menu.

From reading the code, this also changes the badge in two other places:

- **Rerun form:** the badge currently opens a fresh form for the latest version. Through the menu's path, the form would still be a rerun of that job, with its parameters.
- **Workflow editor:** the tool step form uses the same card, so the badge currently navigates away from the editor to the tool form. Through the menu's path, it would update the step's version in place.

</details>

## Alternative Approaches

The versions menu could put the picked version in the URL, or the badge could force a reload. We prefer the shared path because it is a small change and leaves one way to switch versions.

<details><summary>Alternatives In Detail</summary>

### Alternative: Put the picked version in the URL

<details><summary>Description</summary>

#### Details

Picking a version from the menu would update the URL, so the badge's navigation would always be a real one. Reloading or sharing the page would also keep the picked version, which it doesn't today.

#### Why the proposed approach is preferred

A URL change currently rebuilds the whole form. Switching versions from the menu would then also lose what it keeps today, such as tags and output changes, unless that changes too. It is a reasonable improvement of its own.

</details>

### Alternative: Force the badge's navigation

<details><summary>Description</summary>

#### Details

Galaxy's `router.push` accepts a `force` option that rebuilds the form even when the URL is otherwise the same.

#### Why the proposed approach is preferred

It adds a `__vkey__` parameter to the URL and leaves the badge and the menu switching versions in two different ways.

</details>

</details>
