Run via claude-fable-5-2 at high effort.

# E2E test polish: toolshed_install_tool_panel_26_2

Moved the second half of `test_admin_toolshed` onto `navigation.yml` components and waits, added the missing uninstall assertions, and brought back three screenshots, in `baa77657591` (on top of `897a380231b`, not pushed).

The test was **not run and is unverified on release_26.2**, on either backend: the main Tool Shed is unreachable from this host. Every selector it uses was checked against the DOM the real components render in vitest (below), which is not a browser run.

## What changed

**`test_admin_toolshed`** (`lib/galaxy_test/selenium/test_admin_app.py`). No raw finders and no sleeps are left in the test body.

- Installed Only: `admin.toolshed.installed_only`, waited for, then clicked the same way as before (`move_to_and_click`). The 5 s sleep after it is gone; the wait for the upgrade badge covers it.
- Opening the installed repository: `admin.toolshed.installed_repository_link(name, owner)`. The 5 s sleep after it is now a wait for the Uninstall button with the Tool Shed timeout, because those details are requested from the Tool Shed.
- Uninstall: the existing `uninstall_button`, waited for and clicked.
- New, after Uninstall: wait for the uninstalled revision to offer Install again (`install_button(index=2)`, `REPO_INSTALL` timeout). The `admin_toolshed_repo_uninstalled` screenshot is taken after that, so it shows the finished state.
- New, last: `tool_panel_assert_tool_absent(tool_id)` checks the tool panel no longer finds the tool, without a reload. This is the uninstall half of the fix, which the browser test did not cover.

**`navigation.yml`**: `admin.toolshed.installed_only`, `admin.toolshed.installed_repository_link`, `tool_panel.no_results`.

**`NavigatesGalaxy`** (`lib/galaxy/selenium/navigates_galaxy.py`):

- `admin_toolshed_open()`: the two lines that open Admin > Install and Uninstall, used by the install helper and the test.
- `admin_toolshed_install(..., screenshot_prefix=None)`: with a prefix it screenshots the search results, the repository's revisions and the install dialog, each after the wait for that state. Same pattern as `storage_dashboard_cleanup`. The waits are the same ones as before, split into "wait until visible, screenshot, click".
- `tool_panel_search_by_id(tool_id)`: the first lines of `tool_open`, moved out unchanged. `tool_open` calls it. Every Selenium test that opens a tool goes through this, so CI does check this part.
- `tool_panel_assert_tool_absent(tool_id)`: searches the panel for the id, waits for "No results found", then asserts the tool's link is absent.

**Screenshots.** The test passes `screenshot_prefix="admin_toolshed"`, which restores `admin_toolshed_search`, `admin_toolshed_repo_details` and `admin_toolshed_repo_install_settings` under their old names. With the four it already took, it now captures seven states of the component.

## Not acted on

- **`@flakey`**: left as is, as asked. My view: swap it for `skip_if_toolshed_down` once the test has passed on both backends. While it stays, no assertion in this test can fail in CI, including the two added here. The cost John would be accepting is a red Selenium or Playwright job when a Tool Shed search takes over 30 s behind a healthy front page.
- **DOM decoration**: none added. Each element is found by an existing id or class (`#g-table-repository-table`, `.toolshed-repo-actions`, `.name`) plus its visible text. The places a `data-description` would go either cannot take one (`BFormRadioGroup` builds its options from a list) or sit on or next to lines `dev` has already changed (`BBadge` to `GBadge` in `InstalledList/Index.vue`, `BBadge` to `GAlert` in `ToolBox.vue`), so they would conflict on the forward merge for no gain in the test.
- **`install_button(index)` counts Install buttons, not rows.** The two are the same while nothing is installed, which is the only case the helper met before. The new wait after Uninstall depends on the repository having exactly two revisions: until the uninstall finishes only the newer one offers Install, so a second Install button means it is done. The test already depends on that (it installs "the older of two"). I left the selector alone because it is the one with a passing run behind it. If the repository ever gains a third revision, make the selector row-based: `(//td[contains(@class, 'toolshed-repo-actions')])[${index}]//button[normalize-space()='Install']`.
- **`galaxy_ui_driver`'s `admin_toolshed_uninstall` and `revision_status`**: not ported. That helper waits for a table cell reading "Uninstalled", but the status cell is empty for Installed, Uninstalled and Error (`RepositoryDetails/Index.vue` only renders a status that is still in progress), so the wait cannot succeed. Nothing on that branch calls the helper from a test. Worth fixing there.
- **`admin_toolshed_landing` and this test's `admin_landing` screenshots**: not restored. The landing page has nothing to wait on except the Tool Shed's category list, and other tests take `admin_landing`.
- **Sleeps inside `tool_open` and `open_toolbox`** (one `UX_RENDER` each): they predate the branch and every tool test runs through them. Moved, not changed.
- **`client/src/utils/navigation/schema.ts`**: not regenerated. It is generated from `navigation.yml` but has not been updated since #24773, so regenerating would add a large unrelated diff.
- **An `open_toolbox()` before the install**, to make the test's precondition explicit: still left out, for the reason in the test challenge debrief.

## For whoever runs it when the Tool Shed is back

Run it on both backends with `GALAXY_TEST_SKIP_FLAKEY_TESTS_ON_ERROR` unset, so a failure is a failure. A skip is not a pass. The new lines, in the order they run, with what I could not settle from code:

1. `installed_only.wait_for_present()` then `move_to_and_click`. The radio is BootstrapVue's hidden input, so it must be waited for as present, not visible. The click itself is unchanged.
2. `upgrade_notification.wait_for_visible()` now has 10 s, where it had a 5 s sleep plus 10 s.
3. `installed_repository_link(...).wait_for_and_click()` clicks the link button that wraps the name. The old test clicked the same element.
4. `uninstall_button.wait_for_visible(SHED_SEARCH)`, screenshot, click.
5. `install_button(index=2).wait_for_visible(REPO_INSTALL)`.
6. `tool_panel_assert_tool_absent`. If this fails at the "No results found" wait with the fix in place, look at what `/api/tools?in_panel=false` returns right after the uninstall. By reading, the tool leaves `_tools_by_id` inside the DELETE request, before the status becomes Uninstalled.
7. The install dialog screenshot is taken right after the section is typed, with no pause for the dialog to settle. If it looks half-drawn, that is cosmetic.

Red/green to do at the same time: with the `invalidateTools()` call removed from `RepositoryDetails/Index.vue`, the test should fail at `tool_open` (the install half). To see the new check fail on its own, make the call for `Installed` only; the test should then fail in `tool_panel_assert_tool_absent`, at the "No results found" wait.

## Forward merge

- `dev` already has `admin.toolshed.installed_only`, with a selector for its own markup (`GRadioGroup`), and `upgrade_notification` on `.g-badge`. Keep `dev`'s selectors for those two. This branch's test line (`wait_for_present()` then `move_to_and_click`) should work with either selector.
- `tool_panel.no_results` matches by text under `#toolbox-panel`, so by reading it also matches `dev`'s `GAlert`. Not run there.
- `dev`'s copy of the test still has the old sleeping first half; take this branch's version of the whole test.

<details>
<summary>Full detail</summary>

## How the selectors were checked without a browser

A throwaway vitest file (not committed) mounted the real `Toolshed/Index.vue`, with the real search list, installed list, repository details and install dialog, against an MSW-faked Galaxy holding two same-named repositories from different owners and two revisions. It walked both flows and wrote the page's HTML at eleven points. A script then loaded `navigation.yml` with Galaxy's own loader (`load_root_component()`), filled in the parameters the test uses, and counted matches for every `admin.toolshed` selector at every point. Selectors are XPath or simple CSS; the XPath ones were evaluated as written, with lxml.

Each of the eleven `admin.toolshed` selectors matched one element at every point where the test uses it, and never more than one. The two that matter for the new waits:

| Page state | `install_button(index=2)` | `uninstall_button` |
| --- | --- | --- |
| Revisions listed, nothing installed | 1 | 0 |
| Install dialog open | 1 | 0 |
| Installing (spinner, then "Cloning") | 0 | 0 |
| Installed | 0 | 1 |
| Installed Only, repository opened | 0 | 1 |
| Uninstalling (spinner) | 0 | 0 |
| Uninstalled | 1 | 0 |

Also confirmed there:

- `repository_link(name, owner="devteam")` picks one of the two same-named repositories.
- `installed_only` matches the one hidden `input.custom-control-input` with value `false`.
- `installed_repository_link` matches the `button.g-link` in the row, whose text also holds the "Newer version available!" badge. That badge is why this selector matches on the inner `div.name` and steps up to its parent.
- `tool_panel.no_results` matches the one `span.badge.alert-warning` in a mounted `ToolBox` after an `id:` search that finds nothing.

What this does not show: visibility, whether a click lands, timing, either browser driver, or anything about the Tool Shed. happy-dom has no layout.

## Is the absence check sound?

The concern from the test challenge: an "absent" assertion passes trivially before the search has rendered.

- `ToolBox` only renders, with its search field, once the store has tools and sections (`isPanelPopulated` in `ToolPanel.vue`). So the search cannot run against a half-loaded store.
- The search is client-side: `id:<guid>` is a substring match on tool ids from the store. "No results found" shows only when the query is non-empty and its search has finished (`queryFinished && !hasResults`).
- Without the fix the store still holds the tool and its section after the uninstall, the search finds it, "No results found" never shows, and the helper times out at that wait. With the fix the store is refetched and the wait is met.
- The panel shown under "No results found" is the default sectioned one, filtered to tools the store has (`getValidToolsInEachSection`), so a stale panel entry cannot render the link.

One remaining gap, which can only hide a regression, never cause a false failure: the search field debounces for 200 ms. If typing stalled for that long after exactly `id` or `id:`, the panel would run a plain-text search for "id". If that found nothing, "No results found" would show briefly for the wrong query and the absence check could pass before the full query ran. Every longer prefix is a substring of the tool's own id, so it would still find a stale tool. The framework toolbox has many tools with "id" in the name (`identifier_single`, "Hidden Parameter" and others), so that search does find tools, and both drivers type the string in one go.

## Server side, by reading

- Uninstall (`DELETE /api/tool_shed_repositories`) runs in the request: tools are removed from the toolbox (`remove_repository_contents`) before the status is set to `Uninstalled`. `/api/tools?in_panel=false` lists `_tools_by_id`, so it is already without the tool when the page's poll sees the new status.
- The repository list by name and owner still returns the uninstalled record, which is how the page learns the status.
- The Installed Only list is loaded once, so the uninstalled repository's row stays on the page with its details open. That is what lets the test wait for Install there.

## Checks run

From the worktree, with its `.venv` and node 22.20.0:

- `ruff check`, `black --check`, `isort --check` on the two Python files: clean.
- `mypy` on the two Python files, compared with the same run on `897a380231b`: no new errors, and one fewer because the install helper now has a return type (828 against 829; the raw count is noise from checking two files on their own).
- `prettier --check` on `navigation.yml`: clean.
- `vitest run src/components/Toolshed/` plus one test that imports `navigation.yml`: 11 files, 22 tests passed.
- `load_root_component()` loads the file and resolves the new selectors with their parameters (the selector check above).

Not run: `test/unit/selenium` (it starts browsers), any Selenium or Playwright test, a client build.

`navigation.yml` has no schema or lint test of its own. Changing it makes the `tool_form_harness` workflow run in CI.

</details>
