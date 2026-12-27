Run via claude-fable-5-2 at default effort.

# Baseline refactor: selenium_standalone_package

The 26 commits became 14: one "Baseline tests" commit, five refactoring commits that leave `dev`'s behavior alone (two module/method moves, typing, one helper reuse, one extracted method), then eight feature commits. The tree is byte-identical to the pre-restructure head `199538a3609` (both have tree `cd2ab5bc231`). Nothing was pushed.

`selenium_standalone_package_pre_restructure` still marks `199538a3609`.

## New history

| # | Commit | Subject | Built from |
| --- | --- | --- | --- |
| 1 | `62ca0f59568` | Baseline tests for navigation path locators and selenium contexts | `b21099ac254`, `34a82badaef` |
| 2 | `0763372a0cc` | Move the Upload Activity helpers into galaxy.selenium | `cdab8771aac` (the module move), `0f044437259`, `199538a3609` |
| 3 | `97bc32045e5` | Type the Upload Activity helpers and drop most of their mypy relaxations | `db6e3bc8c94` |
| 4 | `be76f9fbc15` | Move workflow extraction and run helpers into NavigatesGalaxy | `d15ca785b9e` (the moves), `cdab8771aac` (`workflow_run_wait_for_ok`) |
| 5 | `cd79eb4e6ae` | Rename workflow extraction outputs through rename_modal_rename | `6a3bfabd5fb` (output half) |
| 6 | `b00fb4f4322` | Build Playwright locators for Targets in one public method | `b8e353d135e` (locator part), `1040bca8583` |
| 7 | `13715969d2a` | Wait for workflow extraction card toggles instead of sleeping | `3891550baed` |
| 8 | `4949700c69b` | Add extract_workflow_rename_input for workflow extraction input cards | `d15ca785b9e` (new helper), `f866d6c4e30`, `42f667b652d`, `6a3bfabd5fb` (input half) |
| 9 | `5341161acc1` | Expose uploaded hids and sub-components publicly | `b8e353d135e` (rest), `b2131f53c13` |
| 10 | `0350e338d59` | Count a composite upload as one dataset when predicting uploaded hids | `f42cd2ce0cb`, `fad295253e9` |
| 11 | `18052354442` | Resolve navigation paths to Targets, not just locators | `f22eebbc1e1`, `8da24724c43`, `a771bd28e9f`, `ed6d3df022d` |
| 12 | `648266684f8` | Document NavigatesGalaxy methods used outside the test suite | `f5e295686e8` |
| 13 | `31acdf4614a` | Keep a Galaxy's path prefix when building its URLs | `809b0171a84`, `27bdee08eec` |
| 14 | `397e9950a31` | Give every Galaxy UI context the Upload Activity helpers | `fd70665756a`, `60538d1ff68`, `4fcb933802a` |

Author and author date come from the main source commit of each. Commits built on one of the original eight keep its `Co-Authored-By: Claude Opus 5.5` trailer.

## Baseline tests (commit 1)

All nine tests pass on `dev` with nothing else from the branch.

- `test_navigation_components.py` is created here with `TREE` and the two `resolve_component_locator` tests. Later commits add their tests around them.
- `test_context.py` gets `context_without_browser` and `test_build_url_uses_the_browser_or_local_base`.
- `test/unit/test_selenium_test_context.py` moves here from `34a82badaef`. That commit's subject ("Keep test-framework context checks out of the selenium package suite") is gone; the test pins that `galaxy_test.selenium.jupyter_context.init` builds a context.

## Refactoring ahead of the feature (commits 2 to 6)

Each applies to `dev` on its own and keeps its behavior.

- **2, module move.** `upload_activity_helpers.py` moves to `galaxy.selenium` at 98% similarity, with the import updated in 41 test modules, `writing_tests.md` and the API docs. It no longer carries `workflow_run_wait_for_ok`, which was an unrelated method move in the same original commit. The public hid methods are not here either: the module moves with `_start_and_wait_for_uploaded_hids` still private.
- **3, typing.** Sits straight after the move so the full `mypy.ini` relaxation block lives for one commit. Here `UsesUploadActivity` still uses the `TYPE_CHECKING` mixin base; mypy passes on the module either way.
- **4, method moves.** The four `extract_workflow_*` helpers and `workflow_run_wait_for_ok` move from the test mixins to `NavigatesGalaxy` with their bodies unchanged. `extract_workflow_rename_input`, its selectors, the `data-input-hid` attribute and its test are new work and went to commit 8.
- **5, helper reuse.** `extract_workflow_rename_output` calls the existing `rename_modal_rename`. The one difference is how the input is cleared (an input event, not `clear()`).
- **6, extracted method.** `playwright_locator` replaces the same Target-or-tuple dispatch at all eight sites in one commit. It was split from "Expose Playwright locators, upload hids and sub-components publicly", whose other two parts are new API and stayed in commit 9.

## Feature commits (7 to 14)

- **8** is written against `rename_modal_rename` from the start, so `workflow_extract.input_rename_input` and `input_rename_confirm` never appear in the history.
- **10** has the target-history flag on `UploadContext` from the start. The thermo debrief placed `fad295253e9` in the module-move commit, but the flag only exists from this commit on.
- **11** includes the label and text fix, so `resolve_component` is never present without it.
- **14** carries the `UsesUploadActivity(NavigatesGalaxy)` subclass change together with the removal of the mixin from the test classes, so `TestDataset(UsesUploadActivity, SeleniumTestCase)` never meets the real subclass.

## Checks

Run on each commit's tree, before committing it:

- `ruff check`, `black --check`, `isort --check` on the Python files that commit touches: clean for all 14.
- Collection of `test/unit/selenium`, `test/unit/test_selenium_test_context.py`, `lib/galaxy_test/selenium` and `test/integration_selenium`: exit 0 for all 14 (1297 tests at commit 2, 1311 at the head).
- `test_navigation_components.py`, `test_context.py`, `test_ui_helpers.py` and `test_selenium_test_context.py`, where present: all pass at every commit (9 at commit 1, 19 at the head).
- mypy from `lib/` on the touched `galaxy.selenium` and `galaxy.navigation` modules at commits 2, 3, 9, 10, 11 and 13: no issues. At commit 3, the same run with the annotations taken back out reports 16 errors, so the check does bite.
- `git diff selenium_standalone_package_pre_restructure HEAD` prints nothing.

At the head only (they launch a browser): `test_smart_components.py` and `test_has_driver.py::TestPlaywrightLocator`, 60 passed.

Not run: E2E (the tree did not change), and mypy as CI runs it (same reason; the thermo-nuclear step ran it on this tree).

## API changes affecting galaxy_ui_driver

None from this step; the tree is unchanged. The restack has 14 new commit ids to sit on.
