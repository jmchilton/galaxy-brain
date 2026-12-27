Run via claude-fable-5-2 at high effort.

# Performance challenges: toolshed_install_tool_panel_26_2

The branch has no SQL, ORM or API changes; its only cost is client requests. The trigger itself is cheap and fires once per transition, which a new request-count test now pins. I found and fixed two real problems, one of them introduced by the branch. Three commits were added on top of `baa77657591`, none pushed.

No Galaxy, Vite or browser was started. Everything below comes from reading the code and from single-file vitest runs against a mocked server. Payload sizes on a real server were not measured. `test_admin_toolshed` was not run and is **unverified on release_26.2**.

## Acted on

### 1. A tool panel that was open during the install was left on "Loading Toolbox" (fixed, `af3b874066d`)

This one came from the branch. The Tools activity opens the side panel without navigating, so it can be open beside Admin > Install and Uninstall. `invalidate()` empties the store under the mounted `ToolPanel`, and `ToolPanel` only loads tools when it is created or its view changes. So the panel dropped its `ToolBox` and showed "Loading Toolbox" until it was closed and reopened. Before the branch it would have stayed usable, with the stale tools.

A new test in `ToolPanel.test.ts` showed it: after `invalidate()` the toolbox was gone and no request followed.

Fix: `ToolPanel.vue` watches whether the store has tools and runs its existing `initializePanel()` when they go from loaded to empty. This costs one `/api/tools?in_panel=false` and one `/api/tool_panels/<view>` per invalidation, and only while a panel is shown. The watcher fires on the loaded-to-empty edge only, so a failed or empty reload cannot loop. The test asserts exactly one more request of each kind.

The panel still shows "Loading Toolbox" while the reload runs, and a typed search is lost because `ToolBox` is remounted. I left that: it happens once per install, to the admin who started it.

That the Tools panel can be open on the admin page is from the code (`to: null, panel: true` in `activitySetup.ts`; admin routes are children of `Analysis`, which holds the `ActivityBar`). I did not confirm it in a browser.

### 2. Closed repository details went back to polling every 2 seconds (fixed, `51833fc04fc`)

This is older than the branch; it is on `release_26.2` and `dev`. `RepositoryDetails` stopped its watcher on unmount with `stopWatchingResource()`. That leaves the watcher's `visibilitychange` listener in place, and the listener restarts a stopped watcher when the tab is next shown. After one switch away from the tab and back, every repository whose details had been opened and then closed was polled again at `/api/tool_shed_repositories?name=&owner=` every 2 seconds, until a page reload.

Measured in vitest: after a hidden/visible cycle, the 6 instances that earlier tests in the file had mounted and unmounted made 30 requests in 5 timer rounds. With the fix, none.

The branch made this matter more. Each such leftover poller still holds its table, so it would also call `invalidate()` and refetch the sections for a transition that a live instance of the same repository already handled.

Fix: call `repositoryWatcher.dispose()` on unmount, as `InstalledList/Monitor.vue` and `composables/jobDetails.ts` already do. One line, with a test that fails without it.

This is a fix to existing behaviour, not to the branch's change, and it is its own commit so it can be dropped or split out. See "Scope" below.

### 3. Request-count test for the trigger (`1cb8ac1a755`, test only)

`Index.test.ts` now records every request the mocked Galaxy receives. The new test runs an install to Installed and then at least five more polls, and asserts:

- `/api/tool_panels/default`: 2 requests in total, one when the details were shown and one when the installation finished;
- `/api/tools`: 1 request, the tool panel's own from before the install. The full tool list is not refetched by the trigger.

It passed on the branch as it was.

## Answers to the questions asked

**Can the trigger fire more than once per real transition?**

- Repeated polls after the state is final: no. The trigger sits inside `repoRevision.status !== x.status`, and `x.status` is updated in the same pass. Pinned by the test above.
- Showing a repository that is already installed: no. The first poll finds `x.status` undefined and no pending action. This was already tested.
- Several `RepositoryDetails` mounted at once: each fires only for transitions of its own repository. A table lists a repository once, and the search and installed lists are never mounted together, so two live instances of one repository are not possible. Leftover pollers of closed instances could fire again; fixed in item 2.
- Several revisions of one repository: yes, twice, in one case that I did not change. See "Not acted on".

**What does a firing cost, and who refetches afterwards?**

- At the transition: one `/api/tool_panels/default`, for the install dialog's section list. Nothing else.
- Later, on demand: the next `ToolPanel` to mount fetches `/api/tools?in_panel=false` and its panel view. The tools list page, the command palette, the interactive tools panel and the data source upload list each call `fetchTools()` and get the full list if nobody did before them. Searches are refetched per query, and tags when My Tools or the tools list needs them.
- Nothing is refetched repeatedly. Each cache is filled once and then checked before any request.

**Is anything fetched eagerly that could wait?** Only the default panel sections. They could be fetched when the install dialog opens instead. I left it: one small request per install.

**Flash of empty state or refetch storm when something else is mounted?** Not a flash but a stuck panel, fixed in item 1. No storm. The workflow editor and the tools list are routes of their own, so they cannot be mounted beside the admin page; other tabs have their own store.

**Does the polling change?** The branch does not touch the interval, the handler or the watch list. My item 2 changes only what happens on unmount.

## Not acted on

- **Two firings for a repository that was updated in place.** `getInstalledRepositoriesByName` files one installed repository under both its `changeset_revision` and its `installed_changeset_revision`. If both revisions are rows in the table, uninstalling it changes both rows in one poll: `invalidate()` runs twice and two `/api/tool_panels/default` requests run side by side, because `fetchToolSections` does not share an in-flight request. Both return the same data. One extra small request, bounded at two; a flag to fire once per poll would be a few lines but needs a two-revision fixture to test. From reading the code, not reproduced.
- **`fetchTools()` does not share an in-flight request on `release_26.2`.** Two consumers that ask while the store is empty each fetch the full list. The command palette can do this on a keystroke while the list is still loading. This is older than the branch and applies to the first load of every page; `invalidate()` opens that window again once per install. `dev` already shares the request (`allToolsRequest`), so I did not port it.
- **A response already in flight when `invalidate()` runs still lands.** A tools, sections or tags request that started before the install finished would fill the cache with the old data, and nothing would invalidate it again. The window is one request long. Speculative; I did not build a reproduction. On `dev` the same applies to `allToolsRequest`, and it would also set `allToolsLoaded`; `galaxy_ui_driver`'s `invalidate()` resets `allToolsLoaded` and the missing-tool requests but not that in-flight request. Worth a look on the forward merge.
- **Interactive tools panel and command palette while empty.** An open interactive tools panel shows an empty list after `invalidate()` until it is reopened. The palette shows no recent or favourite tools until a search refills the store. Neither is a request problem; both recover on the next fetch.
- **Other web processes may not have reloaded their toolbox yet.** The installing process waits for its own toolbox reload; other processes reload when their config watcher sees the changed tool conf. A refetch right at Installed could be answered by a process that still has the old toolbox, and the sections request is the most exposed since it is sent at once. Speculative: I did not trace the reload path fully and could not test it here.
- **Idle polling.** Each open `RepositoryDetails` polls every 2 seconds for as long as it is mounted, whether or not anything is installing. Unchanged by the branch.

## Scope

- Item 2 fixes a polling leak that predates the branch. It is small and the branch made it slightly worse, so I fixed it here, but it could go in its own PR.
- The trigger lives only in `RepositoryDetails`. If the admin closes the details or switches to Installed Only before the installation finishes, nothing invalidates the store and the panel stays stale. The same holds for repositories installed as dependencies of the watched one if they finish after it. Before item 2, a leftover poller could catch these by accident; that is no longer the case. `InstalledList/Monitor.vue` already polls for repositories that are not yet Installed and could be a second trigger. Not a performance matter; noted for the scope evaluation.

## What was run

- `vitest run` on `ToolPanel.test.ts`, `Toolshed/RepositoryDetails/`, `Toolshed/InstalledList/` and `stores/toolStore.test.ts`, under node 22.20.0: 8 files, 38 tests, all pass on `af3b874066d`.
- The two fix tests were seen failing before their fixes: the polling test with 45 requests against 10 expected (the extra 5 came from the file's first test, which never unmounted its component; it does now), the tool panel test with the toolbox missing.
- `eslint` and `prettier --check` on the four changed files: no errors, formatting clean. The five eslint warnings are existing ones.
- Not run: whole-project `vue-tsc`, any Selenium or Playwright test, any real server.
