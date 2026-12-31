Run via Fable 5.2 (claude-fable-5-2) at an effort not known to the agent.

The remaining raw selectors moved into `navigation.yml`, the favorite star now carries its state so the helper waits on it, the favorite test proves the panel is filtered, and all three favorite tests capture screenshots; everything run passes on Playwright and Selenium.

# Polish E2E tests debrief

The branch is `2e5f674113f` locally, 16 commits on `origin/dev`, not pushed. It was `ac6442997e5` with 13 commits. The worktree is clean.

## What changed

Three new helper commits, placed before the test commits:

- **`23e1ae5dfa9` Add tool_panel_search.** Replaces the tool panel's search with a query. `tool_open` did this inline and now calls it. Its `UX_RENDER` sleep after the clear came with it and now has a comment.
- **`e9778e49306` Find the data select's toggle and search box through navigation.yml.** `_select_data_by_hid` used `.multiselect__select` and `input.multiselect__input` directly. They are now `tool_form.parameter_data_select_toggle` and `parameter_data_select_search`.
- **`7125cb4e5c2` Find the panel's top-level favorites through navigation.yml.** The favorites reorder test in `test_tool_panel_search.py` matched the list, its items and their drag handles with its own selectors. They are now five `tool_panel` targets: `favorites_list`, `favorite_items`, `favorite_item`, `favorite_item_of_type` and `favorite_item_drag_handle`.

Changes folded into existing commits:

- **Favorites helper commit (now `a10b4df1e1f`, message updated).**
  - `data-favorite` moved from the panel's `Tool.vue` into `ToolFavoriteButton.vue`, so the form's star has it too. `useToolsListCardActions` returns `isFavorite` for this. The attribute is inert.
  - New target `tool_form.favorite_button_in_state`.
  - `tool_form_toggle_favorite` reads the star's state, clicks, and waits for the opposite state. On a server without the attribute it only clicks.
- **`test_favorite_tool_from_tool_form` (now `cd28b288607`).**
  - It searches for `multi_data_param` first, so `cat1` is hidden and the other tool is shown.
  - After the favorites toggle it waits for `cat1` to show and the other tool to hide.
  - A second screenshot, `tool_form_favorite_added`.
- **`test_unfavorite_tool_from_tool_form` (now `f29668eb960`).** Screenshot `tool_form_favorite_removed`.
- **`test_favorite_button_needs_login` (now `8d34aad9f4f`).** Screenshot `tool_form_anonymous_without_favorite_button`.

## Does the favorite test now prove the filter

Yes. I removed the star click and ran the test under Playwright: it failed waiting for `multi_data_param` to hide. That run also confirmed the earlier reviews: with no favorites the panel lists every tool, so the old `tool_link("cat1").wait_for_visible()` passed on its own.

## Left as is

- **The `UX_RENDER` sleeps in `ToolFormFiller.fill`.** They predate the branch and are commented. The form sets a `disabled` flag while it rebuilds, but the rebuild starts after a delay, so a wait on it could pass before the rebuild begins. The filler also drives workflow editor forms and older servers.
- **`page.locator` in the reorder test's drag helper.** `playwright_drag_item_above` takes Playwright locators and the test is Playwright only. The locators are now built from the navigation targets.
- **No tour changes.** No stock tour uses a selector this polish touches.

## Test runs

One browser process at a time, headless, against the worktree's running servers.

| Run | Result |
|---|---|
| `test_tool_form.py -k "favorite or tool_form_fill"`, Playwright | 11 passed |
| The same, Selenium | 11 passed |
| `test_tool_panel_search.py`, Playwright, after the rebase | 4 passed |
| `test/unit/selenium/test_tool_form_fill.py`, all backends, after the rebase | 28 passed |
| vitest: `ToolsListCard.test.ts`, `Panels/Common`, `ToolCard` | 29 passed |
| Favorite test with the star click removed, Playwright | failed as intended |

The two `test_tool_form.py` runs were before the rebase, which left the tree identical (`git diff` between the two heads is empty). The Selenium run was on the final tree; the Playwright run differed only by a `-> None` annotation added to `tool_panel_search` afterwards.

`black`, `ruff`, `isort`, `prettier` and `eslint` are clean on the changed files. `git merge-tree --write-tree HEAD jmchilton/<branch>` exits 0 for `selenium_workflow_tests`, `selenium_upload_history_tests` and `selenium_paired_list_swapped_26_2`.

## Not done

- **`test_tool_panel_search.py` on Selenium.** Not run. Its reorder test is Playwright only, and the two tests that run under Selenium were not changed.
- **Other callers of `tool_open`.** Only the 11 tool form tests and the four panel search tests exercised the extracted `tool_panel_search`. The steps and their order are unchanged.
- **No push**, as instructed.

## Observations

- **An empty favorites filter lists every tool** under "No results found". Already in the initial debrief; the negative run above reproduces it.
- **Every favorite star still shares the id `favorite-tool`.** Unchanged.

## Scope ideas

- A test for removing the last favorite while the panel is filtered, once the intended behavior is decided.
- A test for favoriting from the panel's own star.
