Run via Fable 5.2 (claude-fable-5-2) at unknown effort.

## Coordinator top-line

The review found no blocking or medium issues, so no code changed. The cherry-picks match upstream exactly, and GButton, the tooltip directive and the ag-grid cells behave on 26.2 as the PR expects.

Not acted on:

- `entry/generic.js` doesn't import `compat-config`, so `FontAwesomeIcon` isn't on MODE 3 there. No icon carries a listener after this branch, and dev was the same when the PR merged.
- The new test passes with either commit 1 or commit 4 alone, because the click on the svg bubbles to the anchor. It is meant to pin "clicking the icon opens the file browser", which fails on unmodified 26.2.
- A `dragleave` bubbling from the svg can briefly clear the drag highlight on the anchor. dev behaves the same; left alone in a backport.

## Details

Read-only review of `origin/release_26.2..HEAD` (5 commits, base 6724495c325) using git and file reading only. No tests, builds, type checks or linters were run, so nothing below is a statement about test results.

Verdict: no blocking or medium findings. The backport is a faithful copy of the upstream PR, and everything the cherry-picked code relies on is present on release_26.2. Three low-severity notes follow; none needs a code change.

### Findings

**1. Low: the `generic` entry does not import `compat-config`** (`client/src/entry/generic.js:1`)

Only `client/src/entry/analysis/index.ts:1` and `client/tests/vitest/setup.ts:5` import `@/compat-config`. Any Vue rendering in the `generic` bundle would therefore run `FontAwesomeIcon` in the default compat mode (MODE 2) without the `MODE: 3` opt-in. I did not check whether the generic bundle mounts any Vue component at all.

This has no effect at HEAD, because no `<FontAwesomeIcon>` with a listener remains (see "Coverage" below). It is the same on dev at the time of the PR, so it is not a backport regression. Suggested fix: none for this branch. If a listener on an icon is ever reintroduced, it would silently fail only in that bundle.

**2. Low: the new test does not pin commit 4 specifically** (`client/src/components/Collections/BuildFileSetWizard.test.ts:26`)

The test clicks `svg.workbook-upload-helper`. It passes if the listener is on the svg (commit 1 alone) or on the anchor (commit 4, through bubbling). That matches what the commit message claims ("fails on release_26.2 without the FontAwesomeIcon listener fix"), and clicking the svg is what a user does, so I would leave it. Only if the coordinator wants the test to cover the anchor as the control would a second click on `a[aria-label='Upload Completed Workbook']` be worth adding.

**3. Low, upstream design: drag state on the anchor** (`client/src/components/Collections/BuildFileSetWizard.vue:286-287`)

With `dragover`/`dragleave` on the anchor, moving the pointer between the anchor and its child svg fires a bubbling `dragleave`, which sets `isDragging = false` until the next `dragover`. Any flicker would be very brief. This is identical to dev and not something to change in a backport.

### Checked and fine

**Cherry-pick fidelity (item 6)**
- Commits 1-4 are identical to upstream 1ad7732ee8d, 7c288c7f90c, 121add23394 and ee420ede36f. `git show` output differs only by the `(cherry picked from commit ...)` line; author, author date, message and diff (including context lines) match.
- `git diff 36fe2ce8428 HEAD` over the touched files shows only the new `BuildFileSetWizard.test.ts`.
- None of the 12 files touched by the PR differ between the PR's base (1ad7732ee8d^) and release_26.2.

**GButton and tooltip on 26.2 (items 1 and 4)**
- `client/src/components/BaseComponents/GButton.vue` re-exports `GButton` from `client/packages/ui/src/components/GButton.vue`. The 26.2 version has every prop the backport uses: `transparent`, `iconOnly`, `inline`, `size`, `title`.
- 26.2's GButton differs from the PR base only in script (`pressed` default and `aria-pressed`). The styles are the same, so the `.g-icon-only.g-inline` layout (2px padding, inline-flex) is what upstream reviewed.
- GButton renders `:type="$attrs.type ?? 'button'"` (GButton.vue:147). The "Hide Attribute" buttons inside `<BForm @submit>` in `OrganizationForm.vue` and `PersonForm.vue` do not submit the form. The existing Save/Cancel buttons set `type="submit"`/`type="reset"` explicitly.
- `click` is a declared emit on GButton, so compat's INSTANCE_LISTENERS does not affect `@click` on it in a MODE 2 parent.
- `v-g-tooltip` is registered app-wide in `installAppPlugins` (`client/src/utils/mountVueComponent.js:26`), and the four components that use it on the new GButton already used it on the replaced `<span>`.
- `<GButton v-g-tooltip.hover title="...">` is an established 26.2 pattern (e.g. `WorkflowPublishedButtons.vue:67`, `MarkdownEditor.vue:21`). The directive blanks the native `title` while showing, so there is no double tooltip.
- `OrganizationForm.vue` and `PersonForm.vue` already import and register `GButton`. The other files gain the import in the cherry-picked diff.
- ag-grid cell renderers (`CellDiscardComponent`, `PairedDatasetCellComponent`): on 26.2 `AgGridVue` is opted into MODE 3 in `client/src/composables/useAgGrid.ts:9-16`, which the PR base did not have. The renderers themselves carry no `compatConfig`, so they run MODE 2 either way, and the fix does not depend on the mode: GButton's declared `click` emit works in both. These buttons use only the native `title` (no directive), so they do not depend on directive registration inside ag-grid's render context.
- SCSS: the `.paired-action-button` rule is added to the same unscoped block as on dev; the surrounding rules are unchanged on 26.2.
- Selenium selectors still resolve: `.paired-action-icon.fa-unlink`/`.fa-link` (`navigation.yml:643-644`) remain on the svg inside the button, and `.copy-export-link` (`navigation.yml:716`) is now the button.

**`FontAwesomeIcon.compatConfig = { MODE: 3 }` on a MODE 2 app (item 2)**
- One module instance: `client/packages/ui/node_modules/@fortawesome/vue-fontawesome` and `client/node_modules/@fortawesome/vue-fontawesome` resolve to the same pnpm store path (3.3.3), so GButton's spinner and GTable's status icons get the same opt-in.
- No call site passes anything that would behave differently under MODE 3. The only `v-bind` objects on an icon are `shrink` (`ObjectStoreBadgeIcon.vue:36`, `{ transform }`) and `getIconProps` (`GTable.vue:681`, icon/class/title/spin/size). Neither carries listeners, and there is no `.native` on any icon.
- No other code aliases, spreads or re-registers `FontAwesomeIcon`, so no copy escapes the opt-in. The vitest `createStubs` hook only keys on `COMPONENT_V_MODEL`, so stubbing is unaffected.
- `FontAwesomeLayers` and `FontAwesomeLayersText` have no listeners anywhere on 26.2, so leaving them in MODE 2 is harmless.
- The tool shed frontend (`lib/tool_shed/webapp/frontend`) is plain Vue 3 without compat and is unaffected.
- Class/style fallthrough and single invocation of the listener under MODE 3 rest on the PR's `compat-config.test.ts`; I reasoned about them but did not run it.

**Coverage (item 3)**
- A multi-line tag scan at HEAD over `client/src` and `client/packages/ui/src` for `FontAwesomeIcon`, `FontAwesomeLayers`, `FontAwesomeLayersText`, `font-awesome-icon`, `font-awesome-layers` and `Icon` tags with `@`, `v-on`, `v-bind=`, `.native` or `on*=` finds no remaining listener. The coordinator's list of 9 icons in 8 files is complete for this pattern.
- No `<component :is>` renders an icon with listeners.
- Lucide icons (`ContentOptions.vue`, `NodeInspector.vue`, `ToolBar.vue`) are all inside GButtons with no listeners of their own.
- Other third-party Vue 3 components already carry their own MODE 3 opt-ins on 26.2 (`SortableList.ts` for vuedraggable, `useAgGrid.ts`, vue-multiselect via patch). I found no concrete missed case.

**New test, commit 5 (item 5)**
- Same structure as the sibling `SampleSheetWizard.test.ts`: `getLocalVue(true)`, `createTestingPinia`, `setActivePinia`, `withPlugins`, `mount(X as object, ...)`.
- Props match the component's `Props` (`fileSourcesConfigured`, `mode: "standalone"`).
- It asserts the real effect (the hidden input's `click()`), not an internal call, and is a single focused test.
- The commit message's claim that the browser tests set the file on the hidden input directly is accurate (`lib/galaxy_test/selenium/upload_activity_helpers.py:989`).
- origin/dev (7a37cb6d63d) has no `BuildFileSetWizard.test.ts` and keeps the same markup (`@click.prevent="browseFiles"` on the anchor, `svg.workbook-upload-helper`), so the test should merge forward without a conflict and stay valid.

### Not verified
- Anything requiring execution: test results, type check, lint, and real-browser layout of the new buttons (especially the 2x icons inside `size="small"` buttons in the ag-grid cells and the "Hide Attribute" button beside the label).
- Whether the `generic` bundle mounts Vue components.
