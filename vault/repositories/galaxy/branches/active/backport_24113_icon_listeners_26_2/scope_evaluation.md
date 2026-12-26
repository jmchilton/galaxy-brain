Run via Fable 5.2 (claude-fable-5-2) at unknown effort.

**Recommendation: keep the scope as implemented.** The whole of #24113 plus the one BuildFileSetWizard test is the right size for `release_26.2`. The branch already fixes every instance of the bug on 26.2 (9 icons in 8 files), so there is nothing left to generalize, and no older supported release has the bug. Contracting to commit 1 alone would also restore the listeners, but it would leave 26.2's markup different from dev's for no gain and drop the keyboard access the PR's authors asked to have backported.

This evaluation used git, `gh` and file reading only. Nothing was run.

## Possible Decompositions

The branch is 225 added and 31 removed lines in 13 files. These are ways it could split; none is recommended here.

1. **One PR (as implemented).** Five commits: the four cherry-picks, then the new test.
2. **Fix, then markup.**
   - PR A: commit 1 (`compat-config.js` opt-in and `compat-config.test.ts`) and the BuildFileSetWizard test. The test passes with commit 1 alone, because the listener is back on the svg.
   - PR B: commits 2-4 (span to GButton, handlers moved to the anchor) with their two test files. It depends on nothing in A, but lands second so the fix isn't held up by review of the UI changes.
3. **Backport, then test.**
   - PR A: the four cherry-picks, a pure backport of #24113.
   - PR B: the BuildFileSetWizard test, which could instead target dev, since dev has no such test and the same markup.

## Scopes Considered

### 1. As implemented: whole PR plus one test

The four commits of #24113 cherry-picked unchanged, and one vitest test that clicks the workbook upload icon and checks that the hidden file input is clicked.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes all 9 icons with handlers on `<FontAwesomeIcon>` on 26.2.</li><li>Matches what mvdbeek and ahmedhamidawan agreed to backport on the PR.</li><li>26.2 and dev end up with the same markup in the touched components, so later backports to these files apply cleanly.</li><li>The clickable icons become real buttons, reachable by keyboard.</li></ul> | <ul><li>Commits 2-4 change what users see (button padding and focus rings around 8 icons) on a release branch, and nobody has looked at them in a browser on 26.2 yet.</li><li>Merging forward to dev conflicts in three files.</li></ul> |

<details>

The three merge-forward conflicts (`compat-config.js`, `FilterObjectStoreLink.vue`, `ExportLink.test.ts`) come from dev's later work, and dev's side wins in each. dev no longer has the `FontAwesomeIcon.compatConfig` line at all, because #24900 made MODE 3 the global default there. So commit 1 is a 26.2-only mechanism from the day it merges, and commits 2-4 are the part that stays the same on both branches.

</details>

### 2. Contract: commit 1 only, plus the test

Only the MODE 3 opt-in for `FontAwesomeIcon` and its test. The listeners fire again on the svg, and the icons stay inside spans or bare.

| Pros | Cons |
| --- | --- |
| <ul><li>Six lines of production code and no visible change besides the icons working again.</li><li>One merge-forward conflict instead of three.</li></ul> | <ul><li>The icons work with a mouse only; an svg with a click handler can't be focused or activated from the keyboard.</li><li>Not what the PR's authors agreed to backport.</li><li>26.2's markup in 8 components stays different from dev's, so later fixes to them need hand-porting.</li><li>The fix then rests entirely on the compat opt-in. The `generic` entry doesn't import `compat-config`, so an icon rendered there would still lose its listener; with commits 2-4 no icon carries one.</li></ul> |

### 3. Expand: older release branches

Target `release_26.1` or earlier under the oldest-supported-branch policy.

| Pros | Cons |
| --- | --- |
| <ul><li>None; the bug isn't there.</li></ul> | <ul><li>`release_25.1`, `release_26.0` and `release_26.1` all pin Vue 2.7.16 and `@fortawesome/vue-fontawesome` ^2.0.9, with no `@vue/compat`. 26.2 is the first release on Vue 3 compat and vue-fontawesome 3.</li></ul> |

### 4. Expand: other components that lose listeners the same way

Opt other third-party Vue 3 components into MODE 3, or fix other call sites, if any lose listeners under `INSTANCE_LISTENERS`.

| Pros | Cons |
| --- | --- |
| <ul><li>Would close the whole class of bug on 26.2 in one PR.</li></ul> | <ul><li>I found no other case to fix.</li></ul> |

<details>

What I looked at on the branch head:

- ag-grid (`useAgGrid.ts`), vuedraggable (`SortableList.ts`) and vue-multiselect (patch) already opt into MODE 3 on 26.2.
- `VueMonacoEditor` is used once, with `v-model` and no listeners. It declares its emits and a `model` option.
- The one listener on a `router-link` is in `ExportToAnotherGalaxyDialog.vue:209`. The comment in `compat-config.js` says RouterLink opts into MODE 3; I didn't confirm that in the installed package.
- `FontAwesomeLayers` and `FontAwesomeLayersText` have no listeners anywhere, per the normal review's scan.
- Lucide icons sit inside GButtons with no listeners of their own, per the same scan.

Importing `compat-config` in `entry/generic.js` would be a change with no effect today: no icon has a listener after this branch, and dev was the same when the PR merged.

</details>

### 5. Expand: dev follow-ups to the touched files

Bring along later dev commits that touch the same components: `771f19f4cf6` (BLink to GLink), `6827704c695` (BForm to a native form), `fbb439d2d6d` (BFormInput to GFormInput).

| Pros | Cons |
| --- | --- |
| <ul><li>Would remove the `FilterObjectStoreLink.vue` merge-forward conflict.</li></ul> | <ul><li>These are component migrations, not bug fixes, and each belongs to a larger dev series.</li><li>They would turn a backport of one PR into a partial backport of three more.</li></ul> |

### 6. Expand: more tests

A second assertion that clicks the anchor (`a[aria-label='Upload Completed Workbook']`), or a browser test that clicks the icon and handles the file chooser.

| Pros | Cons |
| --- | --- |
| <ul><li>The anchor click would pin commit 4 as well as commit 1; the current test passes with either.</li><li>A browser test would cover the path the existing Selenium helpers skip by writing to the hidden input.</li></ul> | <ul><li>John asked for one test, in its own commit.</li><li>A file chooser test is Playwright-only and needs a server, which is costly to verify here.</li><li>The current test already fails on unmodified 26.2, which is the regression that matters.</li></ul> |

<details>

If John wants any expansion, the anchor click is the cheap one: one more assertion in the existing test file, no new infrastructure. I'd still leave it out, since the bug being fixed is the icon click and the test covers that.

</details>
