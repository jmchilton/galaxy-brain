Run via claude-fable-5-2 at high effort.

# Test challenges: toolshed_install_tool_panel_26_2

Challenged the store unit test and the reworked `test_admin_toolshed` on head `002fe1bf1fb` (base `origin/release_26.2`). Two commits were added, neither pushed:

- `4b0be163463` adds unit tests for the trigger in `RepositoryDetails/Index.vue` and rewrites the store test. Until now the browser test was the only test of the component change, and CI doesn't vouch for it.
- `897a380231b` fixes a bug the new tests found: after an install or uninstall, the install dialog kept listing the old panel sections. Two small changes to application code, with tests.

`test_admin_toolshed` was not changed and not run. It is **unverified on release_26.2**: the main Tool Shed is down for this host. Reading the code, it would fail without the fix at its own wait (details below).

## Not acted on

- **`@flakey` on `test_admin_toolshed`.** This is the reason CI can't vouch for the test: any failure becomes a skip, and it has hidden a broken selector in this test before (`playwright_admin_app`). `writing_tests.md` says a test that needs a remote service should use `skip_if_toolshed_down`, which skips only when the Tool Shed doesn't answer. I left it, because swapping it changes CI for everyone: a slow Tool Shed search behind a healthy front page would turn the Selenium and Playwright jobs red on unrelated PRs. Your call. If you want it, make the swap when the test is next run green on 26.2.
- **An uninstall check in the browser test.** After clicking Uninstall the test sleeps, takes a screenshot and ends; it asserts nothing about the uninstall. A check that the tool leaves the panel without a reload would fail without the fix (the cached search result and tool list still hold it). I didn't write it blind: an "absent" assertion passes before the search has rendered unless it first waits for something positive, and I can't run it to find out. The uninstall path is now covered by a unit test. For the E2E polish step, once the Tool Shed is back: wait for the revision to show Install again (`REPO_INSTALL`) in place of the sleep, then search the panel for the tool id, wait for the empty result, and assert the link is absent.
- **Making the test's precondition explicit.** The test can only fail without the fix if the client loaded the tool list before the install. It does: the tool panel is the default side panel after login. An `open_toolbox()` before the install would pin that, but adds an unverified line for little gain.
- **Moving `toolStore.test.ts` from a mocked `axios` to MSW.** `client/README.md` prefers MSW, but the whole file mocks `axios` at the top. The new test follows the file.
- **The dropped screenshots** (`admin_toolshed_landing`, `admin_toolshed_search`, `admin_toolshed_repo_details`, `admin_toolshed_repo_install_settings`, and this test's `admin_landing`). Nothing in the Galaxy tree or the vault reads those names. Other tests still write `admin_landing`. Nothing to fix.

<details>
<summary>Full detail</summary>

## The store test

`refetches tools and searches after invalidate` tested behaviour through the store's public API, so it stays, rewritten.

Red/green as it stood, with `invalidate()` emptied: failed at its own assertion (`expected {} to deeply equal { bwa: … }`, line 123); passed with the fix.

Removing one line of `invalidate()` at a time showed two gaps:

| Line removed from `invalidate()` | Old test | New test |
| --- | --- | --- |
| `rawToolsById.value = {}` | fails | fails, tools assertion |
| `toolResults.value = {}` | fails, but only because the fixed response sequence went out of step | fails, tools assertion |
| `toolSections.value = {}` | **passes** | fails, sections assertion |
| `toolTagsById.value = null` | **passes** | fails, tags assertion |

The rewrite, `refetches tools, searches, panel sections and tags after invalidate`, answers `axios.get` from a toolbox array the test installs into, in place of four responses in a fixed order. It loads tools, a search, the default sections and the tag mapping, installs a tool, invalidates, loads again, and checks all four through getters (`getToolsById`, `sectionDatalist`, `toolTagNames`).

On the forward merge this test should also catch a `dev` `invalidate()` that forgets `allToolsLoaded`: the second `fetchTools` would not refetch.

## New unit tests for the trigger

`client/src/components/Toolshed/RepositoryDetails/Index.test.ts` already existed with one shallow smoke test, which I left alone. The new tests mount the component fully, with the real install dialog, against an MSW-mocked Galaxy whose toolbox and repository status the test changes between polls. Polling runs on fake timers; a helper fires pending timers until the page shows the expected button. Each test loads the tool store first, as a user with the tool panel open would have, and then asserts on what a later `fetchTools()` sees.

| Test | Covers |
| --- | --- |
| makes the tool panel reload its tools once an installation finishes | Install, `Cloning`, then `Installed`. The usual path: the revision has left the wait map by the time it is installed, so only `x.status !== undefined` marks it as watched. |
| …when an installation finishes before any progress showed | Install, then `Installed` on the next poll. Only the wait map marks it as watched. |
| …once an uninstall finishes | `Installed` to `Uninstalled`. |
| keeps the loaded tools when showing a repository that is already installed | The `watched` guard: opening an installed repository's details must not drop the cache. |
| offers the changed panel sections for the next installation | The `fetchToolSections("default")` after `invalidate()`. In `897a380231b`. |

Each mutation of `Index.vue` below fails at a test's own assertion; with the code as committed all pass.

| Mutation | Failing tests |
| --- | --- |
| no `invalidateTools()` call | both install tests, uninstall, sections |
| no `watched &&` | already installed |
| `Installed` only | uninstall, sections |
| `watched` = status known only | install without progress |
| `watched` = wait map only | install with progress |
| no `fetchToolSections("default")` after invalidate | sections |
| `toolSections` destructured from the store, as before | sections |

Cost: about 150 lines of test, 1.5 s of test time. These overlap the browser test on the install path. I kept them because that test is skipped in CI in practice, and it never reaches the uninstall transition, the quick-install path or the guard.

## The bug the tests found

`Index.vue` had `const { toolSections, … } = useToolStore()`. That takes the object the store holds at setup. `invalidate()` assigns a new object, so the component kept showing the old sections, and the `fetchToolSections("default")` the branch added after `invalidate()` filled an object the component no longer looked at. Effect: after an install or uninstall, the Target Section list in the install dialog stayed stale until the details were reopened. Not a regression (it was never refreshed before), but the added refetch did nothing for this component.

Fix in `897a380231b`:

- `Index.vue` takes `toolSections` with `storeToRefs`.
- `InstallationSettings.vue`: `toolSections` is now `Object.values(this.currentPanel ?? {})`. With the first change the dialog can be handed no panel between `invalidate()` and the refetch's answer. Before, it threw `TypeError: Cannot convert undefined or null to object` on its own default prop value (`null`). Test: `offers no sections while the tool panel is loading` in `InstallationSettings.test.js`, red before the change at that `TypeError`.

No other component destructures tool store state this way; the rest use `storeToRefs` or take only getter functions.

## `test_admin_toolshed`, by reading

Not run. What it asserts now:

1. `admin_toolshed_install` ends by waiting for an Uninstall button (`REPO_INSTALL`), so the install is confirmed.
2. `tool_open(<guid>)` searches the panel by id and waits for the tool's link. This is the fix's assertion.
3. The Installed Only view shows the upgrade badge.
4. Uninstall is clicked. Nothing is asserted after it.

Without the fix, step 2 fails at `tool_link.wait_for_present()` inside `tool_open`. After login the tool panel is the default side panel (`activityStore`, default `"tools"`), so `ToolPanel` has already called `fetchTools()` and `toolsById` is full. Opening the panel again after the install finds it non-empty and doesn't refetch. The id search is new and does reach the server, but `getToolsById` filters its ids through the stale `toolsById`, so no link renders. The record says this was seen red on `galaxy_ui_driver`'s older 26.2 base; I haven't reproduced it.

In CI that failure is a skip, because of `@flakey` and `GALAXY_TEST_SKIP_FLAKEY_TESTS_ON_ERROR`.

`galaxy_ui_driver` has an `admin_toolshed_uninstall` helper, but its copy of this test doesn't use it either; the uninstall steps are inline there too.

## Other checks

- **Baseline rule.** The branch has no "Baseline tests" commit. `4b0be163463` holds tests that pass on `002fe1bf1fb`'s application code and fail without it. The sections test fails on `002fe1bf1fb` and passes with `897a380231b`, so it is committed with that fix.
- **Practices.** Component tests use MSW, `getLocalVue()`, selector constants and `vi.waitFor`, per `client/README.md`. They use `mount`, not `shallowMount`: the point is the table's buttons, the dialog and the store working together.
- **API and integration tests.** None on the branch; nothing server-side changed.

## Results

From `client/`, node 22.20.0, single files only:

- `vitest run src/components/Toolshed/ src/stores/toolStore.test.ts`: 11 files, 29 tests passed.
- The three changed test files, three times in a row: 16 tests passed each time.
- `eslint` on the changed files: 0 errors; 6 warnings, all on lines the branch doesn't touch. `prettier --check`: clean.
- `vue-tsc` limited to `toolStore.test.ts`, `Index.test.ts` and `Index.vue`: no errors in those files. It reported 8 errors in other files (`process`, `NodeJS`), which come from narrowing the include list. The whole-project type-check was not run, to save memory.

## Unverified

- `test_admin_toolshed` on release_26.2, on either backend.
- The whole-project `vue-tsc` and the full client unit suite.
- The dialog fix in a browser. It is covered by unit tests with the real dialog only.

## For the other hardening steps

- The trigger only fires while `RepositoryDetails` is mounted and polling. It sits in the row details of the search and Installed Only tables, so collapsing the row, running another search or leaving the page before the install finishes means nothing invalidates, and the panel stays stale until a reload. The "Currently installing…" monitor (`InstalledList/Monitor.vue`) polls too and doesn't invalidate. Worth weighing in the scope evaluation.
- The new tests touch `toolStore.test.ts` and `RepositoryDetails/Index.test.ts`; expect to resolve those by hand on the forward merge if `dev` changed them.

</details>
