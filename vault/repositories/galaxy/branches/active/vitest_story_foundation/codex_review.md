Run via gpt-6.3-astra at high effort.

# Codex review: vitest_story_foundation

Reviewed `7a37cb6d63d..8d97808f622` (without the lockfile and `mockServiceWorker.js`) with codex-cli 0.180.0. Codex listed 23 findings; I acted on 14 and left 9. Five fixup commits, not squashed or pushed.

**How it ran.** Codex's command sandbox can't start on this machine (`bwrap: loopback: Failed RTM_NEWADDR: Operation not permitted`), so its first attempt reviewed nothing. I kept `-s read-only`, turned its GitHub connector off, and gave it the diff, the surrounding source and library excerpts as input, then a second round with most of the further files it asked for. It could not browse the repository. The review below is its final list; it withdrew nothing from the first round.

## Acted on

| Fixup | Belongs to | Change |
| --- | --- | --- |
| `ce880bac3a9` | Add Storybook with Vitest browser plays | Stories load galaxy-ui's `tokens.css`. Dev's `97b7947ea4b` moved the colour, spacing and type tokens there and only the analysis entry imported it, so `--color-blue-600` was empty in every story. |
| `7d40e073a94` | same | Story isolation, below. |
| `77079508476` | same | `useStoryMount()`, below. |
| `30be759d570` | same | README: `pnpm test` runs the unit tests only; stories are collected from `src`; axe checks a story once, after its play, so a static story can still be worth keeping; `todo` violations don't fail. |
| `b3318450561` | Document readable client test patterns | The mocking example used `vue-router/composables`, which no longer exists, right under the sentence saying such a mock does nothing. |

**Story isolation**

- Requests and console messages from a story's loaders were cleared before the check, so they passed. Clearing now happens before the story's loaders.
- All stories shared one router: a story that navigated left the next one at its URL. Each app now gets its own.
- After a story spied on `console.error`, the next story's messages were reported twice, because restoring the spy put back an old wrapper. The console is now wrapped once per page.
- The wait for late requests could end after 10 ms if there had been no recent request. It now always waits for 50 quiet milliseconds.
- A request never answered, or a handler that threw, made every later story in the file wait the full 2 seconds. Requests in flight are now forgotten between stories.

**`useStoryMount()`**

- A story's handlers now merge with the app-wide ones by name, as in Storybook. Before, the app-wide ones were always installed, so a story that removed one (`configuration: []`) still got its answer in a unit test.
- `global.stubs` given as a list of names was silently ignored; it now works.
- Its comment said stories mount "as Storybook renders them"; it now says loaders, `beforeEach` and plays don't run.

## Not acted on

- **A failed play can also fail the next story**: true, reproduced with a slow request. The run is already red with the real failure listed, and a late message can't be traced to its story.
- **`once: true` and generator handlers keep their state between stories**: true of MSW, but no story here or in the descendants uses either.
- **`/api/` requests to another origin aren't caught**: Galaxy's client calls its own origin. A pattern for any origin would also match Vite serving `src/api/`.
- **A second mount in one test keeps the first story's handlers**: resetting on mount would also drop handlers a test installed before mounting, and break a test that mounts two stories together.
- **An error while unmounting skips the remaining unmounts**: Vue Test Utils' `enableAutoUnmount` does the same, and the test fails visibly. That function can't be used here because it throws when a test file also calls it.
- **File-source mock ignores the include and exclude filters**: same as dev's test.
- **Format cards' `data-export-format` no longer checked** and **`g-form-input` class no longer checked**: both dropped on purpose; see [test_challenges_debrief.md](test_challenges_debrief.md).
- **`configurationHandler` duplicates `expectConfigurationRequest`**: a few lines in an older helper whose own comment steers people away from it. Not worth touching its callers here.

Codex also raised stories next to `packages/ui` components, which neither Storybook nor CI collects. I only documented it: none exist, and stories for those components sit next to their wrappers in `src/components/BaseComponents`.

On the other points it was asked about, Codex found no change in unit-suite strictness or import order, no fork-specific CI failure, and no defect in not caching Chromium. It did not confirm how Vitest selects projects.

## Checks

- Throwaway stories and unit tests, since deleted. Before the fixes: the loader request passed unnoticed, the router carried over, the message was reported twice, the token was empty, and the removed handler and listed stub were ignored. After: all behave as described above.
- Not shown failing before the fix: the 10 ms wait (my probe's request was caught anyway) and the 2-second waits. After the fix, the story following a never-answered request took 0.15 s.
- Browser project: 2 files, 10 tests passed.
- With `todo` lifted from the three wizard stories, `target-size` is still the only rule they break now that the tokens load, so their comments are right.
- Affected unit tests (`GDropdownItem`, `HistoryExportWizard`, `serverMock`, `tokensContract`, `tests/vitest`): 10 files, 56 tests passed.
- Type-check, prettier and `storybook build` passed.
- Not run: the full unit suite (shared setup unchanged), and the descendant branches.

## For the rebase

- No exported name or signature changed in `tests/vitest/stories.ts`, `__mocks__/*` or `fileSources.ts`. In `.storybook`, used only by `preview.ts`: `watchConsole` is replaced by `resetConsoleMessages`, and `resetUnmockedRequests` is now `resetRequests`.
- Descendants may see new failures from stricter loader checks, from app-wide handlers a story replaces by name, and from axe, since the real colours and sizes now apply.

## Full review

<details>
<summary>Codex's final findings and coverage</summary>

### 1. Story loaders can make unmocked requests and log warnings without failing the story

P1, test-isolation, certain: `client/.storybook/preview.ts:41`

Storybook's runStory awaits applyLoaders before applyBeforeEach. The project loader installs MSW, then component and story loaders run. Only afterwards does the preview clear unmockedRequests and install watchConsole. This discards fallback requests already recorded and misses console output from the loaders.

**Failure scenario:** A story loader awaits fetch('/api/unhandled'), handles the returned 500 by returning empty data and logs console.warn('Using fallback data'). The preview clears the request and begins watching after the warning. A successful render and play pass both checks.

### 2. Request settling can finish before the first API request reaches MSW

P1, concurrency, certain: `client/.storybook/msw.ts:42`

lastActivity starts at zero and is updated only by worker events. On an idle page where performance.now() already exceeds 50 ms, the loop can exit after its first 10 ms sleep. It also exits at the deadline even when requests remain in flight. Neither exit establishes that all requests initiated by the story have been observed.

**Failure scenario:** A component starts an unawaited fetch('/api/missing') during mount. The worker's request:start arrives 30 ms after the finalizer begins, with no recent request activity. settle returns after roughly 10 ms and the story passes. The eventual fallback entry is discarded or attributed to another story.

### 3. A failed play leaves asynchronous work able to fail the following story

P1, test-isolation, certain: `client/.storybook/preview.ts:45`

The installed runStory awaits the play before applying finalizers and has no finally around it. A rejected play skips failOnUnmockedRequests. Registered cleanup restores the console at the beginning of the next run, but does not cancel or drain outstanding work. The request tracker and console message buffer are shared across stories.

**Failure scenario:** Story A starts a delayed API operation and then fails an assertion. Story B begins in the same story file. A's operation finishes while B is running and logs console.error or starts another unmocked request. B fails its own finalizer with A's error.

### 4. A throwing MSW resolver permanently inflates the in-flight request count

P1, test-isolation, certain: `client/.storybook/msw.ts:22`

The worker increments inFlight on request:start and decrements it only on request:end. The installed handleRequest.ts emits unhandledException and throws at lines 66–74 without emitting request:end. resetUnmockedRequests clears only the request list. The outstanding count therefore survives every subsequent story using the worker.

**Failure scenario:** An API handler throws while constructing a response. After that request, inFlight remains at least one. Every subsequent story waits for the full two-second settling deadline even with no API traffic. A following story that otherwise finishes just under its test timeout can now time out.

### 5. Reused MSW handlers retain one-shot and generator state across stories and unit tests

P1, test-isolation, certain: `client/.storybook/preview.ts:40`

The installed mswLoader resets the handler list and reuses the handler objects from parameters. SetupApi.resetHandlers does not clear handler state. RequestHandler.run skips an already-used once handler and retains resolverIterator and resolverIteratorResult on the handler instance. useStoryMount also reinstalls the same composed-story handler objects. Stateful handlers need fresh instances per execution, or appropriate restoration for one-shot handlers.

**Failure scenario:** Two stories inherit a meta-level GET /api/histories handler configured with once: true. The first consumes it. The second reinstalls the same object, which returns null because isUsed remains true, and receives the unmocked fallback. Repeated unit mounts of the same story have the same problem. A shared generator similarly continues at the previous story's next response.

### 6. The API fallback misses requests to another origin with an /api/ pathname

P1, api-mocking, likely: `client/.storybook/msw.ts:14`

isApiRequest classifies requests by pathname regardless of origin. The fallback uses a relative MSW handler path, which normalizePath rebases against the current location. Requests to another origin therefore miss that fallback, and worker.start explicitly bypasses unhandled requests.

**Failure scenario:** A component accidentally uses an absolute URL such as https://other.example/api/histories while the story runs on localhost. The request is counted as API activity but does not match the localhost fallback. If the remote response is readable or the component handles the network failure quietly, the story passes without reporting the unmocked API request.

### 7. Every Vue application in the preview shares one mutable router

P1, test-isolation, certain: `client/.storybook/preview.ts:27`

The router and its memory history are constructed at module scope, while Pinia is constructed inside setup. Mutations to the router object therefore survive creation of another app. The existing createTestRouter in tests/vitest/helpers.js already provides the catch-all memory-router pattern. Its browser-safe portion could be extracted and used per app.

**Failure scenario:** Story A replaces router.push with a spy to inspect navigation. Story B mounts in the same preview and receives the same router object, including the replacement method. Its navigation is silently intercepted by A's spy.

### 8. Unit mounts do not reproduce Storybook's named MSW handler overrides

P1, api-contract, certain: `client/tests/vitest/stories.ts:81`

The browser combines project and story parameters before resolving handlers. The unit helper unconditionally installs every app handler and then prepends flattened story handlers. Once group names have been discarded, an inherited handler cannot be removed by overriding its group. The local resolver also omits the installed addon's filter(Boolean) behavior. Default merging and handler normalization need equivalent semantics in both projects.

**Failure scenario:** A story sets parameters.msw.handlers.configuration to an empty array to remove the inherited configuration handler. The browser group contributes no handlers and an unexpected GET /api/configuration reaches the fallback. The unit mount still has configurationHandler({}), which returns a successful empty object and masks the unexpected request.

### 9. useStoryMount skips story loaders and beforeEach setup

P1, api-contract, certain: `client/tests/vitest/stories.ts:84`

The helper passes the composed functional component directly to mount. In the supplied composeStory implementation, invoking that function initializes a context, merges args and renders. The separate load method runs loaders and beforeEach callbacks. The helper never invokes it, despite promising to mount stories as Storybook renders them.

**Failure scenario:** A story loader returns a user fixture and its render function reads context.loaded.user.name. The browser populates loaded before rendering. The unit helper renders with an empty loaded object and throws when reading name. A story beforeEach that seeds a fixture is similarly skipped.

### 10. Storybook omits Galaxy UI's global design-token stylesheet

P1, rendering, likely: `client/.storybook/preview.ts:5`

The analysis entry imports @galaxyproject/galaxy-ui/tokens.css explicitly. custom_theme_variables.scss states that palette, semantic colors, spacing and typography come from that stylesheet and defines only app-level tokens. Neither the preview's global imports nor the UI barrel installs the token stylesheet. Components such as GDropdownItem use these variables without fallbacks, so the browser tests can render different styles from Galaxy.

**Failure scenario:** Render the dropdown story with keyboard focus on an item. Its focus outline and shadow reference --color-grey-100 and --color-blue-600. Without the token declarations those CSS values are invalid, so focus styling and accessibility observations can differ from the application. The same omission affects spacing and color variables throughout the UI package.

### 11. A failing story beforeEach can leave an installed console wrapper behind

P2, test-isolation, certain: `client/.storybook/console.ts:12`

Storybook collects beforeEach cleanup callbacks locally and only pushes them into its cleanup list after the entire applyBeforeEach promise resolves. If a component or story beforeEach throws after the preview has called watchConsole, the returned restoration callback is lost. The next watcher captures the abandoned wrapper as its original console method.

**Failure scenario:** A story beforeEach throws during fixture initialization. The following story logs one warning. Both wrappers append it to the same messages array, producing duplicate diagnostics. Restoring the new watcher leaves the old wrapper installed.

### 12. Mounting another story in the same unit test retains the first story's API handlers

P2, test-isolation, certain: `client/tests/vitest/stories.ts:82`

Each mount adds handlers to the shared server. useServerMock resets them only in afterEach, and unmounting a wrapper does not remove its handlers. The second mount inherits endpoints that only the first story mocked.

**Failure scenario:** A test mounts a story with a GET /api/histories handler, unmounts it and mounts a different story without that handler. An unintended histories request from the second story receives the first story's fixture instead of the missing-handler response.

### 13. One teardown exception prevents cleanup of all remaining story mounts

P2, test-isolation, certain: `client/tests/vitest/stories.ts:75`

The cleanup removes every wrapper from the tracking array before calling forEach. If an unmount throws, iteration stops immediately and the remaining wrappers have already been forgotten. Cleanup should attempt every unmount while preserving any errors for the test runner.

**Failure scenario:** A test mounts two stories attached to document.body. The first wrapper throws during unmount. The second wrapper is never unmounted and is no longer in mounted, leaving its DOM and listeners available to the next test.

### 14. Array-form Vue Test Utils stubs are converted into numeric property names

P2, api-contract, certain: `client/tests/vitest/stories.ts:62`

mergeGlobal spreads stubs into an object after casting them to object. Vue Test Utils explicitly accepts an array and converts each component name into a true entry at lines 214–222 of its installed bundle. The helper converts the array into an ordinary object first, preventing that normalization.

**Failure scenario:** A caller passes global.stubs: ['GDropdownItem'] to mountStory. The resulting stubs object is { '0': 'GDropdownItem' } instead of { GDropdownItem: true }. The real child component remains mounted.

### 15. Stories beside workspace UI components are excluded from Storybook and browser CI

P2, test-discovery, certain: `client/.storybook/main.ts:10`

The stories glob covers only client/src. The unit project explicitly includes packages/*/src, and the actual GDropdown and GDropdownItem implementations live in packages/ui/src/components. The addon derives its browser story paths from the Storybook glob.

**Failure scenario:** A contributor follows the README and adds client/packages/ui/src/components/GDropdown.stories.ts beside GDropdown.vue with a failing play. It is outside ../src/**/*.stories.ts, so it is absent from the Storybook catalog and browser story transform. CI remains green.

### 16. The file-source mock ignores the endpoint's include and exclude filters

P2, api-mocking, certain: `client/src/components/History/Export/HistoryExportWizard.stories.ts:27`

The wizard requests non-RDM sources and RDM sources separately. fetchFileSources sends include_kind and exclude_kind, while the story handler returns the identical plugins array for every query. This produces responses that violate the endpoint's filtering contract and cannot detect regressions that interchange the two filters.

**Failure scenario:** With fileSources([posixSource]), a request to /api/remote_files/plugins?include_kind=rdm receives the writable POSIX source. A query excluding RDM receives the same result. The fixture therefore supplies a writable RDM result in a scenario intended to contain only a POSIX source.

### 17. The rewritten format checks no longer verify the identifiers on the rendered cards

P2, test-coverage, certain: `client/src/components/History/Export/HistoryExportWizard.stories.ts:61`

The base test located each card by data-export-format and verified its corresponding label. The play checks only ordered heading text. ExportFormatSelector.vue binds the identifier separately from the click handler, so checking the exported model value does not verify the DOM identifier.

**Failure scenario:** The selector drops the data-export-format binding or swaps the two attribute values while preserving heading text and click behavior. Both new export plays pass, whereas the base test fails.

### 18. The file-name rewrite drops the explicit Galaxy form-input styling check

P2, test-coverage, certain: `client/src/components/History/Export/HistoryExportWizard.stories.ts:131`

The former export-summary test asserted that #exported-file-name had the g-form-input class. The replacement checks visibility, placeholder, required state and enablement, leaving that previously asserted styling contract uncovered.

**Failure scenario:** The file-name field is replaced with an unstyled native input that retains its label, required attribute, placeholder and binding. SuggestsRemoteFileName passes, whereas the previous class assertion fails.

### 19. The README still describes pnpm test as running all client tests

P2, documentation, certain: `client/README.md:162`

package.json explicitly selects the unit project for test, test:watch, test:ui and test:coverage. The workflow separately invokes test:browser. Most HistoryExportWizard behavioral assertions have moved out of the unit suite.

**Failure scenario:** A developer changes wizard navigation and runs pnpm test following the instruction that it executes all client tests. The remaining sanitizer unit test passes while the broken navigation play is never executed locally.

### 20. The module-mocking example targets the obsolete vue-router/composables path

P2, documentation, certain: `client/README.md:480`

The new guidance requires mocking the module the component imports, but its example mocks vue-router/composables. The Vitest configuration aliases vue-router to the local adapter, which exports useRoute directly. Mocking the subpath does not replace that export.

**Failure scenario:** A developer copies the example for a component importing useRoute from vue-router. The component receives the adapter's actual route instead of the fixture with params.id equal to '123', so the test exercises the wrong route.

### 21. The guidance to omit static stories can remove accessibility coverage of the initial state

P2, documentation, certain: `client/README.md:526`

The README says a separate static story is unnecessary when a play has the same setup. The installed accessibility addon runs axe in afterEach, after the play has changed the DOM. The Storybook-specific README correctly explains that only the final state is audited.

**Failure scenario:** A contributor removes DownloadOnly because ExportsDirectDownload uses the same initial setup. The remaining plays all navigate away from the format step before axe runs. An accessibility violation confined to the initial format cards then escapes the browser suite.

### 22. The client README overstates which accessibility violations fail browser CI

P2, documentation, certain: `client/README.md:528`

The installed addon always records a report for an audited story, but marks violations in todo stories as warnings and only invokes the failing matcher for failed reports. Three wizard stories explicitly use todo. Their exemption covers every violation found in those stories, including newly introduced ones.

**Failure scenario:** An unrelated accessibility regression is introduced on the remote export summary alongside the existing target-size issue. SuggestsRemoteFileName still runs axe and records a warning, but pnpm test:browser passes despite the README's unconditional failure claim.

### 23. The configuration endpoint now has two independent mock factories

P3, reuse, certain: `client/src/api/client/__mocks__/http.ts:55`

configurationHandler duplicates the GET /api/configuration fixture already provided by expectConfigurationRequest in tests/vitest/helpers.js. The new implementation uses an untyped response while the existing implementation uses a typed response. The browser-safe implementation can be shared with the existing helper without importing Vitest into Storybook.

**Failure scenario:** The same configuration fixture can currently be constructed through two separate implementations with different response typing. Changing the configuration response construction in one leaves the other implementation unchanged, creating inconsistent behavior between stories and existing tests.

### Coverage notes

Reviewed the supplied 7a37cb6d63d..HEAD diff and both rounds of source excerpts without executing commands or using connectors. Generated files were excluded as requested. No earlier finding was withdrawn. The array-stub finding is upgraded from speculative to certain because the installed Vue Test Utils explicitly supports array normalization. The teardown finding is corrected to remove the suggestion that enableAutoUnmount alone fixes exception handling, since its implementation also uses an unguarded forEach and forbids duplicate registration. The two wizard coverage findings are retained as specific DOM contract regressions. The supplied Vite hash implementation rules out build-timestamp-based optimizer invalidation. The unit warning filters and legacy import ordering preserve the base behavior. The CI steps are blocking, and the supplied workflow establishes no fork-specific failure. No defect was established from the absence of a Chromium cache. The omitted Vue Router and Pinia bundles, inherited @vue/tsconfig settings, Vitest project resolution and the actual Vue renderToCanvas implementation limit verification of their internal behavior. The relevant paths are client/node_modules/vue-router/dist/vue-router.mjs, client/node_modules/pinia/dist/pinia.mjs, client/node_modules/@vue/tsconfig/tsconfig.json, client/node_modules/vitest/dist/chunks/*.js and client/node_modules/@storybook/vue3/dist/_browser-chunks/chunk-X42PMG4S.js.

**Files reviewed:** `.github/workflows/client-unit.yaml`, `.gitignore`, `.pre-commit-config.yaml.sample`, `client/.prettierignore`, `client/.storybook/README.md`, `client/.storybook/console.ts`, `client/.storybook/main.ts`, `client/.storybook/msw.ts`, `client/.storybook/preview.ts`, `client/.storybook/viteConfig.ts`, `client/README.md`, `client/package.json`, `client/tsconfig.json`, `client/types/msw-storybook-addon.d.ts`, `client/vite.config.mjs`, `client/vite-plugin-galaxy-legacy.js`, `client/vite-plugin-entry-loader.js`, `client/vite-plugin-legacy-libraries-first.js`, `client/vitest.config.mts`, `client/vitest.storybook.config.mts`, `client/tests/vitest/setup.ts`, `client/tests/vitest/vueWarnings.ts`, `client/tests/vitest/stories.ts`, `client/tests/vitest/helpers.js`, `client/tests/vitest/__mocks__/vue-test-utils-adapter.ts`, `client/tests/vitest/__mocks__/vue-router-adapter.ts`, `client/tests/test-data/fileSources.ts`, `client/src/api/client/__mocks__/http.ts`, `client/src/api/client/__mocks__/index.ts`, `client/src/api/remoteFiles.ts`, `client/src/compat-config.js`, `client/src/legacy-libraries.js`, `client/src/legacy-bootstrap-vue.js`, `client/src/utils/mountVueComponent.js`, `client/src/config/development.js`, `client/src/config/production.js`, `client/src/config/testing.js`, `client/src/entry/analysis/index.ts`, `client/src/style/scss/base.scss`, `client/src/style/scss/custom_theme_variables.scss`, `client/packages/ui/src/index.ts`, `client/src/composables/fileSources.ts`, `client/src/composables/__mocks__/config.ts`, `client/src/components/BaseComponents/GDropdownItem.stories.ts`, `client/src/components/BaseComponents/GDropdownItem.test.ts`, `client/packages/ui/src/components/GDropdownItem.vue`, `client/packages/ui/src/components/GDropdown.vue`, `client/src/components/History/Export/HistoryExportWizard.vue`, `client/src/components/History/Export/HistoryExportWizard.stories.ts`, `client/src/components/History/Export/HistoryExportWizard.test.ts`, `client/src/components/Common/ExportFormatSelector.vue`, `client/src/components/Common/ExportRemoteSourceSelector.vue`, `client/src/components/Common/RDMDestinationSelector.vue`, `client/src/components/Common/RDMDestinationSelector.test.ts`, `client/src/components/User/UserBeaconSettings.vue`, `client/src/components/User/UserBeaconSettings.test.ts`, `client/src/entry/analysis/modules/Register.vue`, `client/src/entry/analysis/modules/Register.test.ts`, `client/src/utils/parseBool.ts`, `client/src/utils/parseBool.test.ts`, `client/node_modules/msw-storybook-addon/build/csf3.mjs`, `client/node_modules/msw/src/core/SetupApi.ts`, `client/node_modules/msw/src/core/handlers/RequestHandler.ts`, `client/node_modules/msw/src/core/utils/handleRequest.ts`, `client/node_modules/msw/src/core/utils/matching/normalizePath.ts`, `client/node_modules/@storybook/addon-vitest/dist/vitest-plugin/setup-file.js`, `client/node_modules/@storybook/addon-vitest/dist/vitest-plugin/setup-file-with-project-annotations.js`, `client/node_modules/@storybook/addon-vitest/dist/vitest-plugin/test-utils.js`, `client/node_modules/@storybook/addon-vitest/dist/vitest-plugin/index.js`, `client/node_modules/@storybook/addon-a11y/dist/preview.js`, `client/node_modules/@storybook/addon-a11y/dist/_browser-chunks/chunk-NYNS5KES.js`, `client/node_modules/@storybook/vue3/dist/entry-preview.js`, `client/node_modules/storybook/dist/_browser-chunks/chunk-M6YZR3ZW.js`, `client/node_modules/vite/dist/node/chunks/node.js`, `client/node_modules/@vue/test-utils/dist/vue-test-utils.esm-bundler.mjs`

</details>
