Run via Fable 5.2 (claude-fable-5-2) at unknown effort.

## Coordinator top-line

The review passed the branch and asked for nothing in the four cherry-picked commits. I applied its three suggestions to the new test (A1-A3): `wrapper.get` in place of `find`, plain `getLocalVue()`, and no separate testing pinia. The simplified test passes on the branch and still fails without the fix; it is at `f7d2a113764`.

Not acted on:

- A drop test for the handlers commit 4 moved to the anchor. The request was for one test that clicks the icon.
- B1-B7, the follow-ups for dev: one shared workbook upload trigger, the repeated icon button blocks, 2x icons in small buttons, selectors that still target the svg, the unpaired cell that can't be reached by keyboard, untested converted sites, and the possible drag highlight flicker. None belongs in a backport that should match upstream.

## Details

Reviewed `git diff origin/release_26.2..HEAD` (5 commits, 13 files, +225/-31) in
`/home/ubuntu/projects/worktrees/galaxy/branch/backport_24113_icon_listeners_26_2`.
Read-only: git and file reading only. No tests, type checks, linters or builds were run, so
nothing below is confirmed by execution.

### Verdict

Passes the approval bar. No structural regression, no file near 1k lines
(`BuildFileSetWizard.vue` 363, `PairedDatasetCellComponent.vue` 238), no new branching, no new
wrappers. Nothing in commits 1-4 should be changed in the backport. Commit 5 is sound; it has
three small, optional tightenings (A1-A3).

### What I checked

- **Cherry-pick fidelity.** `git patch-id --stable` of each of commits 1-4 equals the patch-id of
  the upstream commit named in its `cherry picked from` trailer (1ad7732ee8d, 7c288c7f90c,
  121add23394, ee420ede36f). Author is mvdbeek on all four; committer is John.
- **Coverage.** After the branch, a multi-line search of `client/src/**/*.vue` for
  `<FontAwesomeIcon>` / `<font-awesome-icon>` opening tags carrying `@event`, `v-on:`, `v-on=` or
  `v-bind="$attrs|$listeners"` finds none. No aliases (`FontAwesomeIcon as X`) or `h(FontAwesomeIcon`
  render calls with listeners outside the new test. A search like this can still miss an icon
  rendered through a wrapper component that forwards listeners, but commit 1 fixes those at the
  source anyway, since it changes `FontAwesomeIcon` itself.
- **Selectors.** `navigation.yml` `link_button` / `unlink_button` still target
  `.paired-action-icon.fa-*` (the svg). The svg is now inside the button, so a click on it bubbles
  to the button; the selectors keep working. `.copy-export-link` moved from the svg to the button
  and has no other consumer in `client/src` besides the new test.
- **compat-config wiring.** `@/compat-config` is imported by `src/entry/analysis/index.ts` and
  `tests/vitest/setup.ts`, so `compat-config.test.ts` exercises the real config without importing
  it itself.

### (a) Worth changing in this backport

Commits 1-4: nothing. They are byte-faithful and should stay that way.

Commit 5 (`client/src/components/Collections/BuildFileSetWizard.test.ts`), at full strictness:

- **A1 (low). Use `get` instead of `find` for the two lookups.** If the file input is not found,
  `fileInput.element` is undefined and `vi.spyOn(undefined, "click")` fails with a message about
  spying, not about the missing selector. If the svg is not found, `trigger` on an empty wrapper
  gives a similarly indirect error. `wrapper.get(...)` fails with the selector in the message.
  This matters here because the test's job is to fail on unfixed code, and the failure should be
  the assertion (`toHaveBeenCalledTimes(1)`), not a lookup error.
- **A2 (low). `getLocalVue(true)` asks for instrumented localization that the test never reads.**
  It looks copied from `SampleSheetWizard.test.ts`. `getLocalVue()` states the test's needs more
  honestly. Not verified by running.
- **A3 (low, check before acting). The pinia setup may be more than this test needs.**
  `getLocalVue()` already creates and activates a pinia; the test then builds a testing pinia,
  activates it, and swaps it in with `withPlugins`. That matches the sibling wizard tests, and the
  stubbed actions may be what keeps child steps from fetching on mount, so it may be needed. If the
  test passes cleanly with plain `global: getLocalVue()`, the file loses three imports and the
  `mountWizard` helper can become an inline `mount`. If it does not, keep it as is; a one-line
  comment saying why the testing pinia is needed would then earn its place.

Things I looked at in commit 5 and would leave alone:

- **Clicking `svg.workbook-upload-helper` rather than the anchor.** This is the right target. It is
  the only element whose click reaches `browseFiles` at every commit from 1 onward (handler on the
  svg after commit 1, on the anchor after commit 4, reached by bubbling), it fails on unmodified
  26.2, and it is what a user actually clicks. Targeting the anchor would tie the test to commit 4.
- **Spying on the hidden input's `click`.** It asserts the observable effect (the file browser is
  asked to open) through `data-description="workbook shortcut file input"`, which
  `HiddenWorkbookUploadInput.vue` documents as a test hook and `navigation.yml` already uses. It
  does not reach into `useWorkbookDropHandling`.
- **`BuildFileSetWizard as object`.** Same cast as the three upstream tests in this PR; consistent.
- **Click only, no drop test.** Commit 4 also moved `drop` / `dragover` / `dragleave` to the
  anchor and nothing covers them. The stated scope is a click test, so this is not a defect in
  commit 5. A drop test would be cheap to add to the same file if the coordinator wants the moved
  handlers pinned too; otherwise see B6.

### (b) Better raised as follow-ups on dev

None of these justify diverging from upstream in the backport.

- **B1 (medium). The workbook upload trigger is implemented three times, and the PR left the one
  it touched as an anchor.** Commits 2-3 turn clickable icons into `GButton`s, but commit 4 keeps
  `<a href="#" @click.prevent>` with `aria-label`, `title` and a tooltip in `BuildFileSetWizard`.
  `SampleSheetWizard.vue:598` and `wizard/CardUploadWorkbook.vue:43` each have their own
  `BLink href="#" @click.prevent="browseFiles"`. `useWorkbookDropHandling` returns
  `FontAwesomeIcon` and `faUpload` from a composable and calls the input through
  `ref as unknown as HasBrowse`. The cleaner shape is one small component that owns the hidden
  input, the button, and the drop handlers and emits the parsed workbook; the cast, the
  component-returned-from-a-composable, and the three hand-wired templates all go away.
- **B2 (low-medium). Seven near-identical `GButton transparent icon-only inline title=...` blocks,
  with two tooltip styles.** The five form/link sites add `v-g-tooltip.hover`; the two ag-grid cell
  renderers use the native `title` only. `OrganizationForm.vue` and `PersonForm.vue` carry the same
  nine lines because the two forms are already copies of each other; a shared attribute-row
  component would remove both the old and the new duplication.
- **B3 (low). `size="2x"` icons inside `size="small"` buttons** in `CellDiscardComponent` and
  `PairedDatasetCellComponent`. The two size settings pull in opposite directions, and the paired
  cell needs a CSS override (`margin-right: 0` on `.paired-action-icon` inside
  `.paired-action-button`, with a comment about 6px of padding) to compensate. Sizing the button
  and letting the icon inherit would remove the override.
- **B4 (low). `navigation.yml` `link_button` / `unlink_button` still select the svg.** They work by
  bubbling, but the names now describe a real button that the selectors do not point at.
- **B5 (low). The unpaired cell is still a `div` with `@click` and drag handlers**
  (`PairedDatasetCellComponent.vue` ~140-150), not keyboard reachable. Same accessibility problem
  the PR fixed for its neighbours, outside the PR's listener-on-icon scope.
- **B6 (low). Five of the converted sites have no test**: `FilterObjectStoreLink`, `DatasetSource`,
  `OrganizationForm`, `PersonForm`, `CellDiscardComponent`; and the moved drop handlers in
  `BuildFileSetWizard`. `compat-config.test.ts` covers the mechanism for all of them, so the gap
  is in the button conversions, not the listener fix.
- **B7 (nit). `dragleave` on the anchor can fire when the pointer crosses onto the child svg**,
  briefly clearing `isDragging` until the next `dragover`. Cosmetic highlight flicker at most; not
  observed, inferred from the markup.

### Notes for the coordinator

- Commit 1 alone restores every listener. Commits 2-4 are accessibility and markup changes that
  also alter padding and spacing on a stable branch. That is in the requested scope ("the whole
  PR"); it is the part worth a look in the browser check.
- On dev the `FontAwesomeIcon.compatConfig = { MODE: 3 }` line is expected to be superseded by the
  move to MODE 3, which is why `compat-config.js` conflicts on merge forward.
- No security findings.
