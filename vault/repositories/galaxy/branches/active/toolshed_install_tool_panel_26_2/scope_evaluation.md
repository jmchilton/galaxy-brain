Run via claude-fable-5-2 at high effort.

**Recommendation: expand, modestly. Also drop the tool caches when the install or uninstall request itself finishes, so the refresh no longer depends on the repository's details row staying open. Keep everything else as implemented, and keep `release_26.2` as the target.** Four hardening steps (test challenge, performance, Codex as a P1, quality review) raised the same gap: the trigger only fires while `RepositoryDetails` is mounted and polling. They proposed a store that tracks running installs. That is not needed. Galaxy installs inside the request: `POST /api/tool_shed_repositories` answers only after the repository and its dependency repositories are installed, and `DELETE` only after the uninstall. The request the page already awaits therefore finishes at the right moment wherever the admin has gone, and calling `invalidate()` there is about ten lines and two or three unit tests. The status trigger stays as the fallback for a request a proxy cuts off. I do not recommend the tracker store, reloading in place, a move to `dev`, splitting out the side fixes, or a server-side toolbox version on this branch. No other action in the 26.2 client changes the toolbox. The hold on the browser test is unchanged: `test_admin_toolshed` is unverified on `release_26.2`, and the expansion adds nothing to it.

That the request stays open for the whole installation is from reading the server code (`install_repository_revision` calls `InstallRepositoryManager.install`, which installs each repository in a loop before returning). It was not run.

## Possible Decompositions

The branch at `664a104d4e6` is 527 added and 73 removed lines in 11 files, in 8 commits on `origin/release_26.2`. I was given head `69943b40dee`; while I worked, another step folded a three-line type fix in `toolStore.test.ts` into commit 6, which changed the hashes of commits 6 to 8 and nothing this evaluation depends on.

| Part | Added | Removed | Files |
| --- | --- | --- | --- |
| Application code | 75 | 13 | `toolStore.ts`, `ToolPanel.vue`, `RepositoryDetails/Index.vue`, `InstallationSettings.vue` |
| Unit tests | 349 | 18 | `Index.test.ts`, `toolStore.test.ts`, `ToolPanel.test.ts`, `InstallationSettings.test.js` |
| Browser test, helpers, selectors | 103 | 42 | `test_admin_app.py`, `navigates_galaxy.py`, `navigation.yml` |

The original commit was 64 lines. Most of the growth is unit tests. The recommended expansion would land in commit 8 or as a ninth commit.

These are ways it could split; none is recommended here.

**One PR.** All 8 commits, opened once `test_admin_toolshed` has passed on 26.2.

**Side fixes, browser test rework, the fix.**

1. Commits 1 to 3: baseline tests, the polling leak, the install dialog guard. Client code with unit tests, standing on the base. Nothing in them needs the Tool Shed, so this piece could go up now.
2. Commits 4 and 5: `tool_panel_search_by_id()` and `test_admin_toolshed` moved to components and waits. Test code only. Needs a green browser run first.
3. Commits 6 to 8: the store, the tool panel reload, the trigger, and the two browser assertions. Depends on 1 for the test harness and the dialog guard, and on 2 for the helpers.

**The fix with unit tests, then the browser test.**

1. Commits 1 to 3 and 6 to 8, without commit 8's changes under `lib/` and to `navigation.yml`.
2. Commits 4 and 5 plus those changes.

The first PR's own tests do not need the Tool Shed. It would still ship with no browser evidence, which is what John's hold is there to prevent, so this split only helps if he lifts the hold for the client half.

**Polling leak alone, first.** Commit 2 with the part of commit 1 it uses. It is a bug on `release_26.2` and `dev` regardless of the tool panel, and is the smallest piece that can go up today. The rest follows as one PR.

**Fix in one commit.** Commits 6 and 7 change nothing a user can see until commit 8 calls them. Squashing 6 to 8 gives one fix commit, in any of the layouts above.

## Scopes considered

### 1. As implemented

`toolStore.invalidate()` drops the cached tools, tags, searches and panel sections. `RepositoryDetails` calls it when a revision it is polling reaches Installed or Uninstalled, and `ToolPanel` reloads when its tools vanish. The polling leak fix, the dialog guard and the reworked browser test ride along.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes the GTN flow: search, install, wait for Installed, use the tool</li><li>75 lines of application code, no API or database change</li><li>Each piece has unit tests that fail without it</li><li>Where it does not fire, behaviour is the same as before the branch</li></ul> | <ul><li>Nothing fires if the row is collapsed, another search is run, Installed Only is chosen, or the admin leaves the page before the install finishes</li><li>Dependency repositories that finish after the watched one are missed</li><li>The fix works or not depending on where the admin was looking, which is hard to explain in a PR</li></ul> |

Shippable if John declines the expansion, with the gap stated in the PR description.

### 2. Also invalidate when the request finishes (recommended)

After `services.installRepository()` or `services.uninstallRepository()` resolves, call `invalidate()`. The awaited request is not tied to the component, so it finishes after an unmount too. The status trigger stays for requests that fail or time out while the install carries on.

| Pros | Cons |
| --- | --- |
| <ul><li>Closes the gap for all four ways of leaving the row</li><li>Covers dependency repositories, since the request answers after all of them</li><li>About ten lines; no new store, no new polling</li><li>Ties the cache to the action that changes the toolbox, which a view's status poll does not</li><li>Covers the monitor's uninstall call for free if placed with the service</li></ul> | <ul><li>Two triggers. In the usual case both fire, so an open tool panel may reload twice per install</li><li>A request cut off by a proxy after the admin left the row is still missed</li><li>Code that runs after its component is gone, unless it moves to the service or a small wrapper</li><li>The unit tests' fake Galaxy answers the POST at once; it has to hold it to model the server</li></ul> |

<details>
<summary>Details</summary>

- Call sites: `onInstallRepository`, `uninstallRepository` and `resetRepository` in `RepositoryDetails/Index.vue`, and `uninstallRepository` in `InstalledList/Monitor.vue`. These are the only callers of the two service methods.
- Leaving the page means in-app navigation. A real page reload rebuilds the store anyway.
- With this trigger `invalidate()` can run while the admin is anywhere in the app, so the store's guard against answers already in flight and the `ToolPanel` watcher matter more. Both are already on the branch.
- Double firing: the second `invalidate()` costs nothing unless a tool panel is shown and has already reloaded. Whether to suppress it is an implementation choice; a bounded extra reload is acceptable.
- Invalidate on success only. After a failed request the status trigger still covers an install that carries on.
- Tests to add: unmount while the POST is held, release it, and check that the next `fetchTools()` sees the new tool; the same for an uninstall.
- A long install behind a proxy can time out while the install carries on. I did not check how often or under which proxy settings; the status trigger covers that case while the row is open.

</details>

### 3. A tracker of running installs that outlives the component

A store or composable that owns the polling of repositories with an install in progress, keeps polling after the row closes, and invalidates on completion. `RepositoryDetails` and the monitor would read from it.

| Pros | Cons |
| --- | --- |
| <ul><li>One owner for install state, where there are now two pollers</li><li>Also survives a request that a proxy cut off after the admin left the row</li></ul> | <ul><li>Rewrites the polling core of the install page on a release candidate, while its only browser test cannot be run</li><li>Tracks the watched repository, so it still misses dependency repositories</li><li>A new store and about as much test code again</li><li>Its extra coverage over scope 2 is one narrow case</li></ul> |

Not recommended here. Once scope 2 is in, the remaining reason for it is tidiness of the install page, which belongs on `dev` if anyone wants it.

### 4. Reload in place, not drop

`invalidate()` would refetch what the store holds and swap it in, so nothing shown goes empty and consumers need no watcher of their own.

| Pros | Cons |
| --- | --- |
| <ul><li>No "Loading Toolbox" flash, no `ToolPanel` watcher</li><li>The "all tools dropped" flag is not needed</li></ul> | <ul><li>A second loading path beside "fetch when not cached", with its own errors and races</li><li>Still needs the guard against answers in flight, and something for a search that is on screen</li><li>Fetches the full tool list on every install whether or not anything shows it</li><li>Would be redone against `dev`'s store</li></ul> |

Not recommended. The cost of the drop model on this branch is small. By reading:

- `InteractiveToolsPanel` copies its tools into a local list when mounted, so an open one keeps showing that list. That is the same as before the branch, not empty as the performance debrief says.
- The command palette keeps a private "hydrated" flag. After an `invalidate()` with the tool panel closed, it lists no recent or favourite tools until the first tool search refills the store. Making it ask the store on each open is a few lines. I would leave it out and name it in the PR description; it is cheap to add if John wants it.

### 5. A different target branch

Move the PR to `dev`, or back to the oldest supported release with the bug.

| Pros | Cons |
| --- | --- |
| <ul><li>`dev`: no "all tools dropped" flag, since `dev` has `allToolsLoaded`</li><li>`dev`: no hand resolution on the forward merge</li><li>Older release: reaches 26.0 and 26.1 servers</li></ul> | <ul><li>`dev`: misses 26.2.0. `release_26.2` is at rc1, and 26.2 is where the GTN FAQ was checked</li><li>`dev`: still needs the guard against answers in flight; `dev` shares its bulk request but would cache a stale answer the same way</li><li>Older release: the store differs by about 190 lines from 26.0, and `dispose()` is not in 26.1's resource watcher. A second port for a bug that is not a regression and has a reload as workaround</li></ul> |

Keep `release_26.2`. John set that on 2026-12-26, and the reasons still hold: the application change is 75 lines of client code, and what it borrows from `dev` is one three-line flag. A tracker store or a server-side version would have tipped it to `dev`; scope 2 does not.

<details>
<summary>Details: the forward merge</summary>

`fetchTools()` will conflict: `dev` rewrote the lines the branch changes. The right result on `dev`:

- `invalidate()` sets `allToolsLoaded` to false and clears `missingToolRequests`.
- `allToolsDropped` goes away; `allToolsLoaded` does its job.
- `fetchAllTools()` sends its request through `fetchCurrent`, or an `invalidate()` during the shared bulk request saves the old list and marks it loaded.

`galaxy_ui_driver`'s `invalidate()` has only the first of these. It predates both guards, so it is no longer the whole resolution; the record should say so. The store test "refetches tools, searches, panel sections and tags after invalidate" fails on `dev` if `allToolsLoaded` is not reset, so a wrong resolution shows in CI.

`dev` has also changed `InstallationSettings.vue` (71 lines) but not its `toolSections()`, and one import line in `RepositoryDetails/Index.vue`.

</details>

### 6. Split out or drop the side fixes

The polling leak fix, the dialog guard, the `tool_open` extraction and the browser test rework could each leave the PR.

| Pros | Cons |
| --- | --- |
| <ul><li>A smaller fix PR</li><li>The polling leak could merge today, on its own evidence</li></ul> | <ul><li>The dialog guard cannot leave: the fix makes the dialog follow the store, which hands it no panel while sections reload</li><li>The extraction exists only for the new absent-tool assertion</li><li>Without the polling fix a closed row's leftover poller would call `invalidate()` again</li><li>The rework is what lets the browser test assert the fix in both directions</li></ul> |

Keep all four. Each is its own commit already, so John can still split when opening the PR; see the decompositions.

### 7. Other actions in the client that change the toolbox

Hook `invalidate()` into every other admin action that leaves the same caches stale.

| Pros | Cons |
| --- | --- |
| <ul><li>`invalidate()` is the hook any such action would call, one line each</li></ul> | <ul><li>There is nothing to hook on `release_26.2`</li></ul> |

Nothing to do. Checked with grep in `client/src` on the branch:

| Action | In the 26.2 client? | Stale caches? |
| --- | --- | --- |
| Tool Shed install, uninstall, reset (`RepositoryDetails`) | Yes | Covered |
| Uninstall from the "Currently installing" monitor | Bound, but not reachable (see notes) | Covered by scope 2 if placed with the service |
| Installing a newer revision ("Newer version available!") | Yes, through the same Install button | Covered |
| Repository update, activate, deactivate | No | |
| Reload a tool, reload the toolbox | No caller of either endpoint | |
| Manage Metadata (reset metadata) | Yes | No: by reading it rewrites repository metadata and does not reload the toolbox |
| Data tables and data manager reload | Yes | No: tool data tables, not the toolbox |
| Toolbox filters (user preferences) | Yes | No: saving redirects with a full page load |
| User-defined tools | Yes | No: `unprivilegedToolStore`, which reloads itself |

### 8. A server-side toolbox version

Have the server report a toolbox version that the client compares, so any change refreshes the panel: another admin's install, the API, ephemeris, a watched tool conf.

| Pros | Cons |
| --- | --- |
| <ul><li>The only way to see changes this browser did not make</li><li>Would replace every client-side trigger</li></ul> | <ul><li>An API addition, so `dev` only</li><li>`ToolBox._reload_count` is per process, so a usable version needs design</li><li>Needs a decision on what carries it to every client, and at what cost</li><li>The install page would still want immediate feedback</li></ul> |

Not this branch. A candidate for an issue on `dev` if John wants one.

### 9. `@flakey` or `skip_if_toolshed_down`

Swap the decorator on `test_admin_toolshed`, so a failure is a failure and only an unreachable Tool Shed skips.

| Pros | Cons |
| --- | --- |
| <ul><li>With `@flakey` and `GALAXY_TEST_SKIP_FLAKEY_TESTS_ON_ERROR` no assertion in this test can fail in CI, including the two the branch adds</li><li>It is what `writing_tests.md` asks for</li></ul> | <ul><li>A slow Tool Shed search behind a healthy front page turns Selenium and Playwright red on unrelated PRs</li><li>Cannot be judged before the test has run green on both backends</li></ul> |

Keep `@flakey` for now. The swap is a one-line change to make at the green run, in this PR, if John agrees; two steps recommend it and I agree with them. It is not a reason to change scope.

The verification hold is separate from all of the above. The browser test is unverified on `release_26.2` because the main Tool Shed is down for this host. Under any decomposition the pieces that touch `lib/` or `navigation.yml` wait for it. Commits 1 to 3 do not.

## Notes

- By reading, not run: in the "Currently installing" monitor the action button is always Reset, because the list leaves out Installed rows, and the monitor handles only `onUninstall`. So the button does nothing. The same on `release_26.1`. Not this branch's; worth a separate look.
- The performance debrief's concern that another web process may not have reloaded its toolbox when the refetch arrives applies to both triggers equally. It is unverified and not a scope matter.
