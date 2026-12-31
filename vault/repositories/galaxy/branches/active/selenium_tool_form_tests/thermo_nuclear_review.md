Run via Fable 5.2 (claude-fable-5-2) at unknown effort.

# Thermo-nuclear code quality review

Nine findings, none blocking. I acted on four, all folded into the commits they belong to, and left five. The branch is still 16 commits in the same order, and the client diff is unchanged.

Acted on:

- **The data half of `ToolFormFiller.fill` had two interleaved branches.** List and single values each entered a mode, checked for a multiple select and cleared it, in a different order. A new `_fill_data(path, selection)` does it in one flow: enter the mode, read once whether the select is multiple, clear it, pick each item. `_select_data` and `_select_data_by_hid` take `multiple` as an argument, where each used to query the page for it again per item. `_as_hid` replaces `_is_hid` followed by `int(value)` at two sites. Folded into `24e0fc1bb69` (Let tool_form_fill select several datasets).
- **`select_dropdown_item` had an `exact` flag** chosen by a conditional expression that is easy to misread. All four callers in the repository pass an item's whole text ("Switch to 0.1"), so the flag is gone and the helper always matches the whole text. It also returns `False` explicitly and is typed. This fixes the same wrong-version pick for `workflow_editor_set_tool_version` without touching it. Folded into `9a9b18ca195` (Add tool_form_select_version), with the commit message extended.
- **`favorites()` guarded against a shape the API never returns.** User preferences are served as strings, so the helper now parses the JSON directly, without the `isinstance` check and the `or {}`. Folded into `4f82b47aee0`.
- **`total_disk_usage` repeated the request `_current_user` now makes.** It calls the new helper. Same commit.

Not acted on:

- **`navigates_galaxy.py` is 4,377 lines** and `test_tool_form.py` 1,154. Both were over 1,000 before the branch (4,343 and 1,076). The filler logic already lives in `tool_form_filler.py`. Moving the existing `tool_form_*` methods into a module of their own is the right direction, but it rewrites code this branch does not touch and would conflict with the three sibling branches that edit the same file. It belongs on its own branch once those merge.
- **`tool_form_toggle_favorite` flips "true" and "false" by hand** to build the target it waits for. Waiting on the clicked element's attribute would drop one navigation.yml target, but holds an element reference across a re-render. The target wait is retry-safe and passes on both backends.
- **`_drag_favorite_item_above` builds locators with `self.page.locator(target.selector)`.** `HasPlaywrightDriver.playwright_locator` does this from a target, but the test's driver proxy does not expose it. Exposing it widens the shared proxy for one Playwright-only test.
- **The favorites targets in navigation.yml repeat selector fragments** (`favorite_items` repeats `favorites_list`, the drag handle repeats `favorite_item_of_type`). The whole file repeats its prefixes this way, the tool form's parameter targets included; composing them is a navigation.yml change of its own.
- **`assert_disabled` and `_element_to_be_clickable` both run `ARIA_DISABLED_SCRIPT` inline.** Two one-line uses of one constant; a helper would not make either shorter.

Runs after the changes, on the final commits:

| Run | Playwright | Selenium |
| --- | --- | --- |
| `test_tool_form.py -k "favorite or tool_form_fill or version or rerun"` (17 tests) | 17 passed | 17 passed |
| `test_workflow_editor.py -k test_editor_tool_upgrade` (3 tests, the other `select_dropdown_item` callers) | 3 passed | 3 passed |
| `test_tool_panel_search.py` (4 tests) | 4 passed | Playwright only |
| `test/unit/selenium/test_tool_form_fill.py` (28 tests, both backends in one run) | 28 passed | |

In the first Playwright run of the 17, `test_tool_form_fill_by_parameter_path` errored in setup: `Page.goto` to Vite timed out after 30 s, on the first page load after the client files were touched. The other 16 passed in that run and the test passed when rerun alone. `test/integration_selenium/test_workflow_repository_tool_update.py` also calls `select_dropdown_item` ("Switch to 0.1.1") and was not run; it needs a Tool Shed install.

`ruff`, `black` and `isort` are clean on the three edited files. `git merge-tree --write-tree` exits 0 against `selenium_workflow_tests`, `selenium_upload_history_tests` and `selenium_paired_list_swapped_26_2`.

No product bugs found in this pass.

<details>
<summary>Full review</summary>

Reviewed `git diff origin/dev...HEAD` at `c8ef27f7537` (16 commits, 15 files, +278 −91) against the thermo-nuclear standards. Findings are in the skill's priority order.

## Structural regressions

None. The branch moves hand-rolled selectors and API calls behind navigation.yml targets and populator helpers, and `test_tool_panel_search.py` shrinks by 31 lines.

## Missed simplifications

### 1. `fill()`'s data loop: two branches doing the same four steps in different orders

`lib/galaxy/selenium/tool_form_filler.py:86-100` (before).

```python
if isinstance(value, list):
    self._enter_data_mode(key, self._tool_form.parameter_data_input_multiple)
    if not self._is_multiple(key):
        raise ValueError(...)
    self._clear_multiselect_tags(key)
    for item in value:
        self._select_data(key, item)
else:
    if _is_hid(value) and int(value) in self._collection_hids:
        self.enter_collection_mode(key)
    if self._is_multiple(key):
        self._clear_multiselect_tags(key)
    self._select_data(key, value)
```

Both arms are "enter a mode, clear a multiple select, pick items". The only real differences are which mode and whether a single select is an error. On top of that, `_select_data` and `_select_data_by_hid` each called `_is_multiple` again, so a list of N items queried the page for the same fact N+1 times, and `_is_hid(value)` was always followed by `int(value)`.

Remedy, applied: `_fill_data(path, selection)` picks the mode, reads `multiple` once after the switch, clears, and loops. `multiple` is passed down. `_as_hid` returns `int | None`. `_is_multiple` is gone. The `ValueError` for a list on a single select is raised before anything is picked, as before.

### 2. `select_dropdown_item(option_title, exact=False)`

`lib/galaxy/selenium/navigates_galaxy.py:2401-2409` (before).

```python
if " ".join(text.split()) == option_title if exact else option_title in text:
```

A boolean mode on a shared helper, selected by a conditional expression whose precedence a reader has to work out. The four callers (`tool_form_select_version`, `workflow_editor_set_tool_version`, `test_workflow_editor.py:1356`, `test_workflow_repository_tool_update.py:43`) all pass the item's whole text. Substring matching was never wanted; it is why "Switch to 0.1" could click "Switch to 0.1+galaxy6". The flag kept the bug alive for the three callers that do not pass it.

Remedy, applied: one behaviour, whole normalised text. Neither sibling branch changes this function or the lines that call it.

## Boundary and type-contract problems

### 3. `favorites()` tolerates two shapes

`lib/galaxy_test/base/populators.py:1833-1838` (before). `.get("favorites") or {}` followed by `isinstance(favorites, str)`. `UserSerializer.serialize_preferences` returns `dict[str, str]` and `FavoritesManager` stores the value with `json.dumps`, so it is always a JSON string. The check was carried over from the test the helper replaced. Applied: `json.loads(... .get("favorites", "{}"))`.

### 4. `_current_user()` added next to a hand-rolled copy

`total_disk_usage`, the next method, made the same request with its own status check. Applied: it calls `_current_user()`.

`add_favorite` needs the user's encoded id because the favorites routes take `UserIdPathParam`, a decoded id, and not "current". Nothing to change in the helper.

### 5. `_enter_data_mode(path, mode_button: Callable[..., SmartTarget])`

Passing the target factory is a reasonable seam: `enter_collection_mode` and the list path differ only in the button. The silent return when the field has no such mode is deliberate for collection mode (a `data_collection` parameter has no mode buttons) and the list path checks the result. No change.

## File size

### 6. `navigates_galaxy.py` and `test_tool_form.py`

Neither crosses 1,000 lines because of this branch. `navigates_galaxy.py` gains 34 lines net, in four short helpers placed beside their `tool_form_*` and `tool_panel_*` neighbours. `upload_activity_helpers.py` shows the pattern a tool form module would follow. Not acted on; see above.

## Modularity and legibility

### 7. `tool_form_toggle_favorite`

Reads the state, clicks, then waits for `favorite_button_in_state(favorite=<flipped>)`, skipped on servers without `data-favorite`. Two targets and a string flip for one button. An attribute wait on the element would be shorter but less robust. Left.

### 8. Playwright locators from targets in `test_tool_panel_search.py`

`self.page.locator(tool_panel.favorite_item_drag_handle(object_type=...).selector)`. The canonical conversion is `HasPlaywrightDriver.playwright_locator`, which `NavigatesGalaxy` does not proxy. Left.

### 9. Repeated selector fragments in navigation.yml; `ARIA_DISABLED_SCRIPT` used inline twice

Both are small and follow the surrounding code. Left.

## Checked and fine

- `PlaywrightElement.clear` leaving an empty input alone: the guard is in the element wrapper, the canonical layer, and not in the filler.
- `assert_disabled` on Selenium now agrees with the clickable check and with Playwright.
- `tool_panel_search` is extracted from `tool_open` and reused by the favorite test; no duplicate.
- `_clear_multiselect_tags` loops until no tags remain, with a wait per removal.
- Client changes are four inert attributes and one extra value returned from a composable.
- Tests: one behaviour each, API-side setup, assertions on job counts and persisted favorites.

</details>
