Run via claude-fable-5-2 at high effort.

# Thermo-nuclear review: toolshed_install_tool_panel_26_2

Reviewed `origin/release_26.2...04aed93f947` (9 commits) and fixed what I found in six new commits, head `861d40d6cb5`, not pushed. The design holds: one `invalidate()` on the store, which extends its existing "fetch when not cached" model. The review found two defects in it, both fixed:

- **A type error that the client type-check in CI would have rejected.** `8f671432e49`.
- **After an install, the tool panel could list a single tool until a page reload.** `861d40d6cb5`. This touches the condition in `fetchTools()`, and is the one change here that John should look at; see "Decision for John".

The rest is structure: the trigger moved out of the status loop, one stuck state in `ToolPanel` closed, names and comments.

`test_admin_toolshed` was **not run and is unverified on release_26.2**. This step changed no selector, no helper code and no line of the test; only three docstrings in `navigates_galaxy.py`.

## Acted on

| Commit | What |
| --- | --- |
| `8f671432e49` | `getCurrent<T>` inferred its data as `unknown`, so `vue-tsc` failed at two callers (`TS2345`, `saveToolSections` and `saveToolResults`). Present at `04aed93f947` since `1dbdbd8e557`. It now takes `() => Promise<AxiosResponse>`. Renamed to `fetchCurrent`: `get*` in this store are synchronous getters, `fetch*` are requests. The counter sits beside the two functions that use it. `invalidate()`'s comment said "panels" (the store's `panels` are the views, which are kept) and "refetches on next mount" (no longer true). |
| `8342e8ca72d` | The `ToolPanel` watcher skipped a drop that came before the panel's first load finished (`&& panelsFetched.value`, copied from the watcher above it). An `invalidate()` between the tools and the sections arriving left "Loading Toolbox" up. The condition is gone; new test, red with it. |
| `1b3a8f1f282` | `refreshRepositoryStatus()` invalidated the store from inside its per-revision loop. It now records `toolboxChanged` and acts once after the loop. The condition is a function, `changesToolbox(revision, newStatus)`; `watched` was a confusing name next to the file's "watch list". |
| `b3f343f9043` | `Index.test.ts`: `requests?` and `details: VueWrapper \| undefined` were optional and then `!`-asserted at each use. A `fakeGalaxy()` factory builds the log; tests use one handle on the component. |
| `667633c2891` | Docstrings of the three new Selenium helpers name parameters as RST literals, like the rest of the file, and say that `admin_toolshed_install` waits for the installation. |
| `861d40d6cb5` | See below. |

## Decision for John

On `release_26.2` the store takes "has any tool" to mean "has all tools": `fetchTools()` fetches the list only when the store is empty. `invalidate()` empties it. If a component then asks for one tool before anything asks for all of them, the store holds that tool alone, `fetchTools()` does not fetch, and the tool panel lists one tool until a reload. `JobInformation`, `WorkflowStepTitle` and `ToolLink` ask this way, for any tool the store lacks. So: install a repository with the Tools panel closed, look at a job or an invocation, open Tools. That is worse than the bug the branch fixes. A probe test showed it; the same thing already happens on `release_26.2` when one tool is fetched before the first full load, which the branch does not change.

`861d40d6cb5` adds a private flag, `allToolsDropped`: set by `invalidate()`, cleared when the whole list is saved, and checked by `fetchTools()`. Nothing changes before the first `invalidate()`. New store test, red without the check.

I was told not to port dev-only code. This is not dev's code, but it is dev's idea (`allToolsLoaded`, `ba1206881c0`) in three lines. I judged a known way to empty the tool panel worse than that overlap. It is its own commit. The other options are to drop it and accept the case, or to backport dev's flag properly. On the forward merge dev's `allToolsLoaded` replaces it.

## Not acted on

- **Reload in place, not drop.** The store could refetch what it holds and swap it in, so nothing shown ever goes empty: no `ToolPanel` watcher, no "Loading Toolbox", and the interactive tools panel and command palette would not sit empty after an install, as the performance debrief says they do now. I left it. It adds a second loading path beside "fetch when not cached", with its own errors and races; it fetches the whole tool list on every install, which the performance step pinned as not happening; and it would have to be redone against dev's store. Worth doing on dev if the empty panels bother anyone.
- **Where the trigger lives.** Scope; see below.
- **`admin_toolshed_install(query, name, owner)`**, where the test passes the name twice. `galaxy_ui_driver`'s `tool-install` verb calls it with a separate query, so the signature stays.
- **`screenshot_prefix`.** Same pattern as `storage_dashboard_cleanup`, and it is what keeps the test's old screenshot names. Kept.
- **`install_button` and `uninstall_button`** differ by one word. Two named selectors read better in a test than one with a label parameter.
- **`admin.toolshed.search_results`** now has no user under `lib/`. It predates the branch, and dev and `galaxy_ui_driver` have it.
- **The unbounded loop in `fetchCurrent`.** It repeats only when `invalidate()` ran during the request, and nothing in a reload calls `invalidate()`. A cap would mean deciding what to cache on giving up. The comment now says when it repeats.
- **The two near-identical install tests.** They differ by the `Cloning` step, which is the point; an `it.each` would put a condition in the test body.
- **`createWrapper`'s six positional parameters** in `ToolPanel.test.ts`. Not the branch's.
- **No test for "once per poll"** with a repository listed under two revisions. It needs a two-revision fixture, and a regression would cost one extra small request.

## Unverified

- `test_admin_toolshed` on release_26.2, on either backend.
- Any of this in a browser. The two `ToolPanel` changes and the store flag are covered by unit tests only.
- The whole-project `vue-tsc`. I type-checked the six changed TypeScript and Vue files with a narrowed include: no errors in them. The nine it did report (`process`, `NodeJS`, `events`) come from narrowing.

## Scope observations

- The trigger is view logic doing a store's job. `RepositoryDetails` knows a revision finished only because it happens to poll while mounted; `InstalledList/Monitor.vue` polls the same server state and does not invalidate. The right owner is one tracker of running installs, a store or composable, that both components read and that invalidates the tool store. I did not build it. `changesToolbox()` is now a function of a revision and its new status, so it can move there.
- The store flag above is the second place where `release_26.2`'s tool store needs something dev already has. If more turn up, targeting dev becomes the cheaper answer.
- `ToolPanel` now reloads when its tools vanish; `InteractiveToolsPanel` and the command palette do not. Each open consumer needs its own watcher under the drop model. That is the cost of the design, and the reason "reload in place" is listed above.

<details>
<summary>Full review</summary>

## Verdict

No structural regression. No file crosses 1,000 lines because of the branch: `toolStore.ts` is 510, `RepositoryDetails/Index.vue` 303, `Index.test.ts` 262; `navigates_galaxy.py` (4,069) and `navigation.yml` (2,096) were far past it already and gain about 50 and 24 lines.

## 1. `toolStore.ts`

**`invalidate()` is the right primitive for this store.** Every `fetch*` already reads "if not cached, request". Clearing four caches makes all of them refetch with no new concept. The alternative, reloading in place, is under "Not acted on".

**But "empty" is this store's only "not loaded" signal, and `invalidate()` leans on it.** That is the single-tool case above. The review rule is "if a branch relies on silent fallback to paper over an unclear invariant, make the boundary explicit". The explicit boundary is dev's `allToolsLoaded`. The flag I added is the smallest piece of it that makes `invalidate()` safe here.

**`getCurrent<T>(request: () => Promise<{ data: T }>)`.** The generic bought nothing and broke the build. `axios.get<T, R>` infers `R` from the expected return type, so `R` became `{ data: T }` with nothing to infer `T` from, and `T` was `unknown`. The two callers that pass the data to a typed `save*` then fail. The tags and all-tools callers cast, which hid it there. The one earlier type-check of this file, in the test challenge step, ran before the helper existed. Now `fetchCurrent(request: () => Promise<AxiosResponse>)`, returning `any` like the plain `axios.get` calls around it.

**Thunks or a path?** `fetchCurrent(() => axios.get(url, config))` could be `fetchCurrent(path, params)`. I kept the thunk: the guarded calls stay textually the same as the unguarded ones beside them (`fetchPanels`, `fetchToolForId`), so the wrapper is the only difference a reader sees.

**The loop.** `for (;;)` with one exit is the direct form; a `do … while` needs two hoisted variables. It ends unless `invalidate()` is called during every repeat, and each call is one observed install or uninstall.

**Not guarded:** `fetchToolForId`. A single definition requested before an uninstall can land after it and sit in the store until the next full load replaces the map. With the flag that load always comes.

**A reactive counter?** `ToolPanel` could watch an exported `invalidations` in place of "tools went empty". It is a more explicit signal but adds public store state for one consumer. Watching the state heals whatever emptied the store. Left.

## 2. `RepositoryDetails/Index.vue`

Before:

```js
if (repoRevision.status !== x.status) {
    const watched = x.status !== undefined || revisionWaitStateMap.has(x.changeset_revision);
    if (watched && [statusInstalled, statusUninstalled].includes(repoRevision.status)) {
        invalidateTools();
        fetchToolSections("default");
    }
```

- A store-wide side effect in the middle of a loop that reconciles table rows.
- `watched` does not mean "on the watch list" (`revisionWaitStateMap`, `removeRevisionFromWatchList`). It means "this is a change and not our first look".
- It fires per row. `getInstalledRepositoriesByName` files an updated repository under two revisions, so two rows can change in one poll.

After: the loop sets `toolboxChanged`; one block after it invalidates and refetches the sections; `changesToolbox()` holds the condition with a one-line comment on the first-look rule. Six mutations of the new code each fail a test's own assertion (status-known only, wait-map only, no first-look guard, Installed only, no trigger, no sections refetch).

I considered a single "statuses loaded" boolean in place of the per-row rule. It would also catch another admin's quick install of a never-installed revision. That is a behaviour change with no test, so I left it.

The explicit `fetchToolSections("default")` after `invalidate()` stays. A watcher that refetches whenever the sections are missing would survive the trigger moving elsewhere, but it is indirection for one call today. If the trigger moves, this line has to become that watcher.

`stopWatchingRepository()` calling `dispose()`, and its comment: right, and the comment says what the code cannot.

## 3. `ToolPanel.vue`

The watcher reuses `initializePanel()`, the component's one loading path. Good. `hasTools` and not `isPanelPopulated`: the latter also goes false when the view changes to an unloaded one, which the watcher above already handles, and both would fire.

The `panelsFetched` condition is covered under "Acted on". Without it two `initializePanel()` runs can overlap in that window; both only fetch what is missing.

## 4. `InstallationSettings.vue`

`Object.values(this.currentPanel ?? {}).filter((x) => x.tools)` replaces a branch that could never be false (`if (panel)` on an array). Fine as it is.

## 5. Tests

- `Index.test.ts`: one fake server whose state the test edits between polls, and helpers named for what the user sees. `pollUntil` and `letPoll` are both needed: one waits for a condition, the other proves nothing happens. `vi.waitFor` alone would not reach the 2 s poll, so the explicit `runOnlyPendingTimers()` is right. The catch-all recorder that "answers nothing" is the correct MSW idiom, and commented.
- `toolStore.test.ts` mocks `axios` like the rest of the file. The held-request test is clear.
- `ToolPanel.test.ts`: both tests go through `createWrapper`'s positional parameters, which makes the calls hard to read. That helper is not the branch's.
- `InstallationSettings.test.js`: the extracted `mountSettings()` is what two tests should share.

## 6. Selenium helpers and `navigation.yml`

Read, not run.

- `admin_toolshed_open()` is two lines with two callers. Fine beside `admin_open()`.
- `admin_toolshed_install()` waits, screenshots, then clicks at each step, so each screenshot shows a settled state. It ends on the Uninstall button for the same row, so returning means installed.
- `tool_panel_search_by_id()` is `tool_open`'s first half, moved unchanged. `tool_panel_assert_tool_absent()` waits for "No results found" before asserting absence; its comment says why.
- Selectors: text and existing ids and classes. The E2E polish debrief's reasons for not adding `data-description` hold. `tool_panel.tool_box` and `tool_panel.toolbox` are older duplicates.
- The test body reads as the scenario. `revision = 2` in the test against `index=` in the helper is a small mismatch I left.

## What was run

From the worktree, node 22.20.0, `.venv` tools:

- `vitest run src/stores/toolStore.test.ts src/components/Toolshed/ src/components/Panels/ToolPanel.test.ts`: 12 files, 46 tests pass on `861d40d6cb5` (44 before this step; two added).
- Red checks: the new `ToolPanel` test fails with the old condition restored (toolbox missing); the new store test fails without the flag check (`['cat1']` for `['cat1', 'bwa']`).
- `eslint` on the changed client files: 0 errors, 5 warnings on lines the branch does not touch. `prettier --check`: clean.
- `vue-tsc` with a narrowed include, at `04aed93f947` and after: the two `TS2345` errors in `toolStore.ts` before, none after.
- `ruff check`, `black --check`, `isort --check` on `navigates_galaxy.py` and `test_admin_app.py`: clean.
- `mypy` on the same two files, before and after: 828 errors both times, identical apart from line numbers.
- The selector check over the saved DOM dumps still runs; no selector changed.

Not run: Galaxy, Vite, any browser or Selenium or Playwright test, a client build, the whole-project `vue-tsc`.

</details>
