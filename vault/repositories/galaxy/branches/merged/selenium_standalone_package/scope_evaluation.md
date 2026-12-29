Run via claude-fable-5-2 at default effort.

# Scope evaluation: selenium_standalone_package

**Recommendation: expand, modestly, by two small additions; nothing should be removed.** (1) Fold in the stacked fix "Count a collection upload as one new history item" (`9ba1f01da04` on `galaxy_ui_driver`: three lines in `start_for_uploaded_hids` plus `test_upload_pair` asserting `[1]`), so the hid helper this branch makes public is right for collection uploads as well as the composite and other-history cases it already fixed. (2) Add a short "Using it outside the test suite" section to `packages/selenium/README.rst` that builds a `GalaxySeleniumContextImpl`, uploads through `upload_context`, and resolves a navigation path, since the only test that showed standalone use was dropped. The `preferences.activity` rename, the clean-up of the moved upload module, a new context constructor, and moving any API to the gxui PR all stay out.

Evaluated on `selenium_standalone_package_pre_restructure` against `origin/dev` `7a37cb6d63d`: 62 files, +463/−261 with rename detection. Without it, the upload helper move is another 1,085 lines each way.

## Possible Decompositions

Not a recommendation to split; these are the cuts available if John wants one. Pieces and what they depend on:

| Piece | Contents | Size (approx.) | Depends on |
| --- | --- | --- | --- |
| P1 Navigation paths | `Target`/`Component.resolve_component`, labels and text, `sub_components`, `SmartComponent.resolve_component`, baseline and new unit tests | 150 lines, 4 files | nothing |
| P2 Playwright locator | `playwright_locator` and its eight internal uses, two unit tests | 60 lines, 2 files | nothing |
| P3 URL prefix | `galaxy_url`, `build_url` in `context.py` and `cli.py`, unit tests | 45 lines, 4 files | nothing; carries the `cli.py` conflict with #24137 and part of the `context.py` and `test_context.py` ones |
| P4 Extraction helpers | five `extract_workflow_*` helpers into `NavigatesGalaxy`, waits in place of sleeps, `rename_modal_rename` reuse, `data-input-hid`, two selectors, `test_extract_rename_input` | 130 lines, 5 files, the only client change | nothing |
| P5 Upload module move | `upload_activity_helpers.py` to `galaxy.selenium`, about 40 test import lines, API docs, `workflow_run_wait_for_ok` | 1,085 moved, 120 changed | nothing |
| P6 Upload module changes | typing and the reduced `mypy.ini` block, dead code removal, public `start_for_uploaded_hids`, composite and other-history hid fixes | 110 lines | P5 |
| P7 Every context uploads | `UsesUploadActivity(NavigatesGalaxy)`, `GalaxySeleniumContext(UsesUploadActivity)`, mixin dropped from about 40 test classes, `writing_tests.md`, import check, Jupyter context test | 170 lines, 46 files | P5; carries the rest of the `context.py` conflict with #24137 |
| P8 Docstrings | ten one-line docstrings on `NavigatesGalaxy` methods | 10 lines | nothing |

**Option A, two PRs by layer.** First P1 + P2 + P3 + P8: small API additions with unit tests only, no E2E run needed, about 265 lines. Then P4 + P5 + P6 + P7: the helper moves and their E2E tests. The first PR has no E2E coverage and its additions have no caller outside unit tests until gxui, which is the weakness the upstreaming rules warn about.

**Option B, three PRs by theme.** P4 alone as an extraction coverage PR (client hook, helper, E2E test), in the style of the other test groups. P5 + P6 + P7 as "Upload Activity helpers for every Galaxy UI context". P1 + P2 + P3 + P8 as in option A. Any order works; none depends on another. Each of the first two has its own E2E motivation.

**Option C, isolate the mechanical move.** First P5 with P7's mixin removal (both edit the same import lines in the same 40 test files, so each file is touched once), with no behaviour change, reviewable by rename detection. Then everything else on top. This answers the "one commit moves 1,000 lines" worry directly, but the first PR's `GalaxySeleniumContext` change is the part that conflicts with #24137.

**Option D, peel off the independents.** P3 on its own first (a real bug fix for Jupyter and `dump_tour` against a Galaxy served under a prefix; it confines the `cli.py` conflict with #24137 to a 45-line PR), optionally P4 on its own, and the rest as one PR. Smallest change from today.

In every option the new README section goes with P7 and the collection hid fix with P6.

## Scopes considered

### 1. As implemented

`galaxy.selenium` gains the extraction helpers, the Upload Activity helpers (moved, typed, on every context), path-to-Target resolution, a public Playwright locator, a prefix-safe URL builder and docstrings; one client attribute and one new E2E test (`test_extract_rename_input`).

| Pros | Cons |
| --- | --- |
| <ul><li>Matches John's 2026-10-09 breakdown (5a to 5d, 7k, 7l, 7n plus a consumer).</li><li>Fork CI green on the starting head; hardening changed no public name gxui uses.</li><li>The move is a rename to Git; the real diff is under 500 lines.</li></ul> | <ul><li>Nothing in the PR shows standalone use: the E2E test that did was dropped, and the README never mentions `GalaxySeleniumContextImpl`.</li><li>`start_for_uploaded_hids` is published with a known wrong answer for collection uploads; the fix sits 30 commits up the stack.</li><li>Three themes (navigation API, extraction, upload) in one PR.</li></ul> |

<details>
<summary>Details</summary>

- `34a82badaef`'s subject ("Keep test-framework context checks out of the selenium package suite") overstates what it does; it only adds `test/unit/test_selenium_test_context.py`. The file sits loose in `test/unit/` until #24137 adds `test/unit/test_selenium/`. A subject fix belongs to the history restructure, not to scope.
- The record's sentence about `UsesUploadActivity` coming first in the bases is stale after the thermo-nuclear review.

</details>

### 2. Modest expansion: finish the hid helper and document standalone use (recommended)

As implemented, plus the collection-upload hid fix with its test, plus a README section showing the package used without the test framework.

| Pros | Cons |
| --- | --- |
| <ul><li>The hid fix is a bug in a method this PR makes public and has already corrected twice; the patch and its red-to-green test exist.</li><li>The README section is the cheapest honest proof of the PR's pitch and gives reviewers something to run.</li><li>Both are small: about 5 library lines, one test edit, about 30 README lines.</li></ul> | <ul><li>`packages/selenium/README.rst` is also edited by gxui and #24137, so placement matters.</li><li>One more commit for the `galaxy_ui_driver` restack to drop.</li><li>The "Upload and history tests" group in the standing record loses its "collection upload counts" item.</li></ul> |

<details>
<summary>Details</summary>

**Hid fix.** `start_for_uploaded_hids` returns one hid per staged file. With `to_list` or `to_paired_list` the upload adds the collection first and its elements as hidden datasets after it, so `start_and_wait_for_uploaded_hids` waits on an element's hid. `9ba1f01da04` returns one hid when `_collection_config` is set and changes `test_uploads.py::test_upload_pair` to assert `[1]`. On this branch the natural home is `_staged_dataset_count`, next to the composite override. The upstreaming plan already says this fix "needs the rename", meaning this branch. E2E to run: `test_upload_pair`, plus `test_composite_file_upload` as the neighbour.

**README section.** Place it after "Building CLI Tools" and before "Development". gxui inserts its section before "Building CLI Tools" and #24137 rewrites lines inside it, so a section after it stays out of both hunks. Contents: `GalaxySeleniumContextImpl({"local_galaxy_url": ..., "driver": {...}})` or `init()` with `galaxy_selenium_context.yml`; a paste upload through `upload_context("paste-content")` ending in `start_and_wait_for_uploaded_hids()`; `components.resolve_component("history_panel.item(hid=1).title")`; a sentence that a Galaxy under a path prefix works. Add `context.py` and `upload_activity_helpers.py` to the "Package Structure" listing. The snippet should be run once by hand against the worktree's Galaxy.

**For the restack.** Drop `9ba1f01da04` by subject. gxui's README section and this one are separate hunks.

</details>

### 3. Fold in the `preferences.activity` to `activity_bar.more` rename

Bring `f4918b8d62d` here because it edits the moved module's `_open_upload_activity`.

| Pros | Cons |
| --- | --- |
| <ul><li>The plan names this PR as one of two homes for it.</li><li>Three lines in a file the PR already moves.</li></ul> | <ul><li>`activity_bar.more` does not exist on `dev`; `861c6136d84` adds the `activity_bar` component, so this branch would have to create it without its test.</li><li>The newer standing record already places "two renames" with the Activity Bar test group.</li><li>Guarantees a conflict with that group in `navigation.yml`.</li></ul> |

Not recommended. It follows `861c6136d84`, as the plan's own alternative says.

### 4. Clean up the moved upload module

Replace the roughly ten raw CSS selectors and the `ExploreZipContext.search_for` sleep with `navigation.yml` entries and waits, fix the phantom hid after `UploadItem.remove`, split the 1,085-line module, and collapse the `BaseUploadContext` wrapper layer. Also the older sleep in `navigate_to_workflow_extraction`.

| Pros | Cons |
| --- | --- |
| <ul><li>The module is now library API, so its debt is more visible.</li><li>The phantom hid is the last known wrong answer from the hid helper.</li></ul> | <ul><li>Any of these defeats rename detection and turns a reviewable move into a rewrite.</li><li>Five stack commits edit this module; each would conflict.</li><li>`UploadItem.remove` has no caller in the tests or gxui, so its fix would land untested unless a test is invented for it.</li><li>The split and the wrapper collapse need the whole upload suite under both backends.</li></ul> |

Not recommended here. Queue as one follow-up branch after this merges: selectors and sleep first, then the wrapper collapse, then the split. The `remove` fix is more than the hid count: later items keep stale row indexes after a removal, so it wants its own test.

### 5. A constructor or E2E test that proves standalone use

Give `GalaxySeleniumContextImpl` a way to take an existing `ConfiguredDriver` and restore the dropped E2E test, or have an E2E test launch a second browser through the dict constructor.

| Pros | Cons |
| --- | --- |
| <ul><li>An executed proof instead of documentation.</li></ul> | <ul><li>The constructor's only caller would be the test; gxui builds from a dict.</li><li>Adds a `context.py` conflict with #24137.</li><li>A second browser per test is slow and adds nothing the upload suite does not already cover now that the mixin is gone from the test classes.</li></ul> |

Not recommended. The import check, the upload suite running through `GalaxySeleniumContext`, and the README section in scope 2 cover it.

### 6. Contract: move gxui-only API to the gxui PR

Take out `sub_components`, `SmartComponent.resolve_component`, `playwright_locator`, public `start_for_uploaded_hids`, `galaxy_url` and the docstrings, under "commits only gxui motivates go up with gxui".

| Pros | Cons |
| --- | --- |
| <ul><li>A PR in which every addition has a caller in tree.</li></ul> | <ul><li>John's breakdown assigns 5b, 5c, 5d and 7n to this PR by name; the gxui-only rule names the CDP port and storage state.</li><li>Most now have callers here: `playwright_locator` replaced eight hand-built lookups, `Component.resolve_component` backs the tours' `resolve_component_locator` and fixed label and text paths, the hid helpers have two E2E callers, `galaxy_url` fixes a prefix bug for Jupyter and `dump_tour`.</li><li>Only `sub_components` (one line) and `SmartComponent.resolve_component` (three lines) are test-only, too small to move.</li><li>Would force API changes on `galaxy_ui_driver` for no reviewer benefit.</li></ul> |

Not recommended.

### 7. Contract: extraction input rename as its own coverage PR

Move `data-input-hid`, the two selectors, `extract_workflow_rename_input` and `test_extract_rename_input` to a separate PR like the other test groups.

| Pros | Cons |
| --- | --- |
| <ul><li>Removes the only client change and makes this PR Python-only.</li><li>Fits the "test group" pattern.</li></ul> | <ul><li>It is this PR's one new E2E test; the rules prefer each PR to grow coverage.</li><li>It is the consumer of the moved extraction helpers' new home.</li><li>20 lines; splitting costs more CI and review than it saves.</li></ul> |

Not recommended as a contraction. It is piece P4 above if John splits the PR.

## Conflicts with #24137, by scope

Unchanged by the recommendation. The trial merge conflicts in `lib/galaxy/selenium/cli.py`, `context.py` and `test/unit/selenium/test_context.py` come from `galaxy_url` and the `GalaxySeleniumContext` base change. Scope 2 adds a README hunk outside #24137's, and nothing in `cli.py`, `context.py` or the package metadata.
