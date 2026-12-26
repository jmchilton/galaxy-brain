Run via claude-opus-5-6 at high effort.

# Thermo-nuclear review: vitest_story_foundation

Reviewed `7a37cb6d63d..f38677d954c`, without the lockfile and `mockServiceWorker.js`. Five findings, all acted on, in seven fixup commits and one new commit (not squashed or pushed). The structure is right to build on. The main defect was that Storybook and its browser tests ran on different Vite configs.

## Acted on

| Commit | Belongs to | Change |
| --- | --- | --- |
| `356a357bf79` | Add Storybook with Vitest browser plays | **One Vite config** for Storybook and the browser tests, `.storybook/vite.config.mts`, instead of a function that patched whichever config it was given. |
| `b8867c706ea` | same | **`useStoryMount()`** no longer reimplements Storybook's handler merging or Vue Test Utils' option merging. |
| `747cd18ba3f`, `e9c5f04b325` | same | The preview uses `createTestRouter()` instead of its own copy. It moved to `tests/vitest/router.ts`, which doesn't import vitest; `helpers.js` still exports it. |
| `9ca6aa677a3` | same | `.storybook/README.md` cut from 48 lines to 21, and the client README's story section tightened. |
| `5b4adc15990` | Document readable client test patterns | The one-paragraph mocking advice is split in two and shorter. |
| `5ddbf2ee73d` | Move HistoryExportWizard tests onto stories | Uses Storybook's `StoryContext` type instead of deriving one. In `vitest_story_play`, 54 story files have a copy of that line. |
| `ed287c25046` | new commit | `expectConfigurationRequest` removed; its two callers use `configurationHandler`. |

### Storybook and the browser tests disagreed

The function put its aliases into the config, but the app's `galaxyLegacyPlugin` adds its own later and Vite prefers the later ones. The tests got the intended aliases only because Storybook's vitest plugin applied the function a second time.

- With the old config, Storybook used runtime-only Vue and the development or production build config, while the tests used full Vue and the testing config. A story whose component has a template passed in the tests and was **blank in built Storybook**. It now renders in both.
- The old function also deleted Storybook's own build options, and the app's entry-loader plugin wrote an unused `iframe.bundled.js` into the Storybook build. Both are gone.

## Not acted on

- **`console.ts` and `msw.ts` keep module-level state**: there is one console and one service worker per page, and each file resets its state before a story. Merging them would only mix two concerns.
- **`StoryOf<typeof stories>`** is a small type that could become an exported `ComposedStory`. 28 descendant files use it and nothing gets simpler.
- **The `pinia` option takes testing-pinia options**, while `mount()`'s `pinia` takes an instance. TypeScript rejects the wrong one, and a rename would touch every caller for little.
- **`useServerMock()` counts its callers**: needed, because `useStoryMount()` calls it and a test may call it too.
- **Two ways to type packages in `tsconfig.json`** (`paths`, and a `.d.ts` for the MSW addon): both follow from `resolvePackageJsonExports: false`. Turning that on is a separate change to the whole client.
- **Vitest `projects` with `--project unit` in four scripts**: a separate config would be simpler, but Storybook's test panel looks for its project in the main config.

## For the rebase

Counts are for the archived `vitest_story_play`.

| Old | New | Descendant uses |
| --- | --- | --- |
| `mountStory(story, { global: { stubs: X } })` | `mountStory(story, { stubs: X })` | 11 calls in 11 files. In `JobOutputs.test.js`, also drop `renderStubDefaultSlot`, which is already the default. |
| `mountStory(story, { global: … })` with anything else | no longer accepted; put it in a story decorator | none |
| `expectConfigurationRequest(http, config)` from `@tests/vitest/helpers` | `configurationHandler(config)` from `@/api/client/__mocks__/http` | `DatasetError` and `WorkflowList` tests; in `vitest_readability`, `ToolCard` too |
| `adaptViteConfig` in `.storybook/viteConfig.ts` | `.storybook/vite.config.mts` | none beyond the infra commit |
| `type PlayContext = Parameters<NonNullable<Story["play"]>>[0]` | `StoryContext` from `@storybook/vue3-vite` | 54 files. Optional; the old line still works. |

- `stubs` takes an object, not a list of names. TypeScript rejects a list; a `.js` test would have it silently ignored.
- Importing `tests/vitest/stories.ts` now sets Storybook's project annotations for that test file, so composed stories carry the app-wide handlers in their parameters.
- `createTestRouter` imports are unchanged, but its body moved, so a descendant commit editing it in `helpers.js` will conflict.

## Checks

On the final tree:

- Full unit suite, run because `helpers.js` changed: 820 files, 7,225 passed, 1 skipped, none failed. A first run was stopped after five files failed on my new `createTestRouter` export, which was undefined at run time; `e9c5f04b325` fixes it.
- Browser project: 2 files, 10 tests passed.
- Type-check, prettier on touched files and eslint on those under `src`: passed.
- `storybook build` passed, no longer warning about Storybook's own fonts. `storybook dev` started, and a wizard play ran to its last step.

Throwaway checks, since deleted:

- A story with a template, and one making an unmocked request, in the browser project: the first passed, the second failed as it should.
- The template story in a build with the old config (blank) and the new one (rendered).
- `useStoryMount()` with default, overridden, removed and listed handlers, stubs and stubbed pinia actions: all as before.
- Type errors for a pinia instance, a list of stubs and the old `global` option.

Not run: the descendant branches, and each commit on its own after squashing. Each fixup merges cleanly onto the commit it belongs to.

## Questions for John

None new. The three existing ones are unchanged.

## Full review

<details>
<summary>Findings in priority order, and what was reviewed without findings</summary>

### 1. The story Vite config depended on who called it (structural)

`adaptViteConfig` mutated its input and ran in three situations: on the app config in Storybook's builder, on the app config in `vitest.storybook.config.mts`, and again on a nearly empty config when Storybook's vitest plugin applied `viteFinal`. Hence its optional chaining and array-or-object alias handling. I dumped the resolved aliases for each case: only the third put its aliases first. Its `alias.find !== "vue"` filter matched nothing, since the app's alias is a regular expression added by a plugin hook.

Remedy: a normal Vite config file that derives from the app's, named as Storybook's `viteConfigPath` and imported by the vitest project. The aliases sit in a plugin that runs last, so they also override Storybook's own Vue alias and `main.ts` needs no `viteFinal`. The app's `build` and `server` sections are left out whole instead of being deleted key by key.

### 2. `useStoryMount()` reimplemented its dependencies (missed simplification)

- `storyHandlers` merged handlers by name to imitate Storybook's parameter merging. Registering the app-wide handlers with `setProjectAnnotations()` makes `composeStories()` do it.
- `mergeGlobal` and `stubsByName` merged six kinds of mount option. Descendants only ever pass stubs, and the repository's `mount()` adapter already merges those, plus pinia and router.
- The remaining options belong together: what a test may vary about a story from outside. Plugins, provides and components are part of the story and belong in it.

### 3. Existing helpers were duplicated

- The preview built its own catch-all memory router because `helpers.js` imports vitest. The fix is to move the function, not copy it.
- `configurationHandler` and `expectConfigurationRequest` mocked the same endpoint. The Codex step left this as not worth touching its callers; there are two, and leaving both gives several hundred commits two names for one thing.

### 4. A derived type in the model story file

`StoryContext` is exported by the framework. As 54 copies show, whatever the example files contain gets copied.

### 5. Documentation

`.storybook/README.md` described "this branch", discussed visual-regression products nobody has adopted, and repeated how plays and failures work. It now covers reviewing and accessibility exceptions only, and the client README covers writing stories. It also now says that `todo` hides every violation in a story from CI, not just the named one.

### Reviewed without findings

- **`__mocks__/http.ts` and `index.ts`**: the split is browser-safe handlers versus the node server, and it is the right one. The two missing-handler fallbacks share one response and differ only in their advice.
- **`vueWarnings.ts`**: one definition for both projects, moved out of `setup.ts` without changing its rules.
- **`preview.ts`**: declarative; the order of its loaders and checks is explained where it matters.
- **Story files**: good models. Setup is in args and handlers, assertions are on roles and names, and helpers are small and local.
- **`fileSources.ts`, the rewritten unit tests, the CI step, `package.json`**: no structural issue. No file is near 1,000 lines.

</details>
