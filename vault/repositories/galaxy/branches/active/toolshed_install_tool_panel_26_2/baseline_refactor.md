Run via claude-fable-5-2 at high effort.

The 15 commits were rebuilt as 8 on `release_26.2`: one "Baseline tests" commit, two fixes and two test refactors that stand on the base without the feature, then the fix in three commits (store, tool panel, Tool Shed trigger). The final tree is byte-identical to the old head `861d40d6cb5`.

The old history is kept as the local branch `toolshed_install_tool_panel_26_2_pre_baseline_refactor` (not pushed). `git diff toolshed_install_tool_panel_26_2_pre_baseline_refactor HEAD` is empty and both have tree `5d77023ffa4`. Nothing was pushed. The fork still has only `002fe1bf1fb`, so the next push has to be a force push.

`test_admin_toolshed` was not run. The three commits that touch it (4, 5 and 8) are **unverified in a browser** on release_26.2.

## New history

| # | Commit | Title | What it holds, and why it stands where it does |
| --- | --- | --- | --- |
| 1 | `53a37360799` | Baseline tests for the Tool Shed repository details page | The fake Galaxy and full-mount helpers in `RepositoryDetails/Index.test.ts`, the unmount the existing test lacked, and one new test: showing an already-installed repository keeps the loaded tools. Test code only. Passes on the base. |
| 2 | `44734c3a823` | Stop polling a Tool Shed repository once its details are closed | `dispose()` on unmount in `RepositoryDetails/Index.vue`, with its test and the request log the test counts with. The leak is on `release_26.2` today and has nothing to do with the tool store. |
| 3 | `2c13604f99a` | Open the Tool Shed install dialog before the panel sections have loaded | The null-panel guard in `InstallationSettings.vue` with its test. On the base the dialog already throws if it is opened before the sections request answers. The fix in commit 8 only makes that window recur after each install. |
| 4 | `ddb6083d836` | Split the tool panel search out of tool_open | `tool_panel_search_by_id()` moved out of `tool_open()`, which calls it. Pure move. |
| 5 | `88431d56487` | Move test_admin_toolshed to navigation components and waits | All `admin.toolshed` selectors (row-based from the start), `admin_toolshed_open()`, `admin_toolshed_install()`, and the test rewritten onto them with waits in place of sleeps. It does not yet check the tool panel. |
| 6 | `a6ee33878ed` | Let the tool store forget its cached toolbox | `toolStore.invalidate()` in its final form: the repeat of requests it overtakes (`fetchCurrent`, typed, under that name) and the dropped-list flag, with the three store tests. No caller yet. |
| 7 | `4e4bf6e5891` | Reload the tool panel when the tool store drops its tools | The `ToolPanel.vue` watcher in its final form (no first-load condition), with both tests. |
| 8 | `69943b40dee` | Refresh the tool panel after Tool Shed installs | The trigger in `RepositoryDetails/Index.vue` in its final form (`changesToolbox()`, acting once after the loop), `storeToRefs` so the dialog follows the reloaded sections, five tests, and the two browser assertions (`tool_open` after install, `tool_panel_assert_tool_absent` after uninstall, `tool_panel.no_results`). |

Commit 5 is a state of `test_admin_toolshed` that did not exist before: the rework without the two tool panel assertions. After the install it stays on the page and clicks Installed Only, as the base test does. The two assertions, the `tool_id` variable, the return to Admin > Install and Uninstall and the docstring line arrive in commit 8.

## Old to new

| Old commit | Went to |
| --- | --- |
| `002fe1bf1fb` original implementation | 5 (helper, selectors, test rework), 6 (`invalidate()`), 8 (trigger, `tool_open` assertion) |
| `4b0be163463` trigger and store tests | 1 (harness, "keeps the loaded tools"), 6 (store test), 8 (install and uninstall tests) |
| `897a380231b` dialog follows the sections | 3 (guard and its test), 8 (`storeToRefs`, sections test) |
| `baa77657591` second half of the browser test | 4 (extract), 5 (components, waits, screenshots), 8 (absent assertion) |
| `1cb8ac1a755` request counts | 8 (test), 2 (request log) |
| `51833fc04fc` polling leak | 2, and 1 for the first test's unmount |
| `af3b874066d`, `8342e8ca72d` panel reload and its fix | 7 |
| `1dbdbd8e557`, `8f671432e49`, `861d40d6cb5` store guards, type fix and rename, dropped-list flag | 6 |
| `04aed93f947` row-based selectors | 5 |
| `1b3a8f1f282` trigger after the loop | 8 |
| `b3f343f9043` test fixture typing | 1 and 2 |
| `667633c2891` docstrings | 4, 5 and 8 |

Commit messages were rewritten for the new shape. The polling fix no longer mentions the tool panel refresh, which now comes after it.

## What was checked, at which commit

Vitest ran single files under node 22.20.0. "Toolshed" is `src/components/Toolshed/` (10 files).

| # | Ran | Result |
| --- | --- | --- |
| base | The final `Index.test.ts` against the base's application code | 2 pass, 6 fail. The 2 are the existing test and "keeps the loaded tools", so that is all the baseline can hold from this file. |
| 1 | `Index.test.ts`; eslint, prettier | 2 passed |
| 2 | The new test without the `dispose()` change, then Toolshed with it; eslint, prettier | Red without (polls went on: 15 where 5 were expected). 17 passed with. |
| 3 | The new test without the guard, then Toolshed with it; eslint, prettier | Red without (`TypeError: Cannot convert undefined or null to object`). 18 passed with. |
| 4 | ruff, black, isort on `navigates_galaxy.py` | Clean |
| 5 | ruff, black, isort on both Python files; `navigation.yml` loaded with `load_root_component()` and every `admin.toolshed` selector resolved | Clean |
| 6 | `toolStore.test.ts`, Toolshed, `ToolPanel.test.ts`; eslint, prettier | 39 passed |
| 7 | `ToolPanel.test.ts` without the watcher, then all three with it; eslint, prettier | Red without (both new tests). 41 passed with. |
| 8 | All three; ruff, black, isort; eslint, prettier; `tool_panel.no_results` resolves | 46 passed. Tree equals the backup. |

Not run: any browser test, a client build, `vue-tsc`, and mypy as a gate (run on the two files alone it reports hundreds of errors across the Selenium package that are not this branch's). The head's content is unchanged, so earlier type checks of the head still hold. The intermediate versions of `Index.test.ts` (commits 1 and 2) passed eslint and vitest but were never through `vue-tsc`.

## What could not be separated, or was left together

- **`toolStore.test.ts` and `ToolPanel.test.ts` have no baseline part.** All five new tests call `invalidate()`.
- **The other six `RepositoryDetails` tests** fail on the base, so they sit with the code they need: one with the polling fix, five with the trigger.
- **`InstallationSettings.test.js`** is not split. Its `mountSettings` helper exists only for the second test, so both are in commit 3.
- **The fake Galaxy in commit 1 is slightly larger than commit 1 uses.** Its handlers for starting an install, an uninstall and the install dialog's config are first exercised in commit 8. They were left in so the fake arrives as one piece. The request log was moved to commit 2, where it is first read.
- **Commit 5 is not a pure refactor of the base test.** As in the original implementation, it installs into a new panel section ("Selenium Test") where the base test chose none, adds a wait after Uninstall, and drops two landing-page screenshots. Without a browser run I did not try to make it match the base more closely.
- **Two helpers have one caller until commit 8:** `tool_panel_search_by_id()` (commit 4) and `admin_toolshed_open()` (commit 5).
- **The fix is three commits, and only the last changes what a user sees.** Commit 6 adds a store function nothing calls and commit 7 a watcher nothing triggers. They could be squashed into one with commit 8 if a single fix commit is preferred.

No content change is proposed.
