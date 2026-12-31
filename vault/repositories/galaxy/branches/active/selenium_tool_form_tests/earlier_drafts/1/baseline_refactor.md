Run via Fable 5.2 at unspecified effort.

Three refactorings of existing code were split out of helper commits and, with the four refactor commits the branch already had, moved ahead of every new helper; the tree is byte-identical to the old HEAD (`1256ddc445c` -> `83ac2688773`, 16 -> 19 commits).

## What changed

The branch now reads: baseline tests, two test-framework fixes, seven commits that only rework existing code, four commits that add helpers, five commits that each add one E2E test.

Split out of a helper commit:

- **Match an item's whole text in select_dropdown_item** (`488e174ed46`), from "Add tool_form_select_version". The whole-text match and the `False` return change an existing helper with three callers. "Add tool_form_select_version" now only adds the helper and its use in `_run_multiple_version_test_tool`; its message lost the paragraph about the match.
- **Read the current user through one populator helper** (`2864eb1b33a`), from "Add populator helpers for a user's favorites". `_current_user()` and `total_disk_usage()` on top of it. The populator commit now adds only `add_favorite` and `favorites` and their use in the favorites reorder test.
- **Separate a data field's mode from its selection in ToolFormFiller** (`6fe2c4828c5`), from "Let tool_form_fill select several datasets for a data parameter". It carries `_fill_data`, `_select_data(path, value, multiple)`, `_as_hid`, `_assert_selected`, `_enter_data_mode` and the unbounded `_clear_multiselect_tags` loop, with `tool_form_fill` accepting what it did before. The feature commit is left with `DataSelection`, the list branch, `parameter_data_input_multiple`, the `ValueError`, the unit test, and the check that a label selection shows as selected.

Moved, content unchanged:

- "Add tool_panel_search" (an extraction from `tool_open`) moved from after the favoriting helpers to first among the refactors.
- "Find the panel's top-level favorites through navigation.yml" moved from last helper commit to before any favorites helper. It only rewrites the existing reorder test's selectors.
- "Find the data select's toggle and search box through navigation.yml" moved ahead of the multiple-datasets feature it used to follow.
- "Find the tool form's data mode buttons by data attributes" stays ahead of the filler commits, now after the commits above.

## Not behavior-neutral

Three of the refactor commits change behavior slightly, as the original commits did:

- `select_dropdown_item` matches whole text instead of a substring.
- `total_disk_usage` fails through `assert_status_code_is_ok` instead of `raise_for_status`, and no longer asserts the key is present before reading it.
- `_clear_multiselect_tags` loops until no tag is left instead of at most 20 times, and the hid assertion message reads "not 3: " instead of "not hid 3".

## Final history

```
ebcaa0c306a Baseline tests: assert_disabled on an enabled element, clear() on a filled input
83d030277d7 Count aria-disabled as disabled in Selenium's assert_disabled
4841f7e5ac0 Leave an empty input alone in PlaywrightElement.clear
d244b2a5b17 Add tool_panel_search
488e174ed46 Match an item's whole text in select_dropdown_item            (new, split)
2864eb1b33a Read the current user through one populator helper            (new, split)
0ca692e5bf0 Find the panel's top-level favorites through navigation.yml   (moved earlier)
d3ce30466aa Find the tool form's data mode buttons by data attributes
002cbd87bbd Find the data select's toggle and search box through navigation.yml (moved earlier)
6fe2c4828c5 Separate a data field's mode from its selection in ToolFormFiller (new, split)
60613416e96 Add tool_form_select_version
fd1e6cb2a11 Add helpers for favoriting a tool from its form and filtering the panel to favorites
a862e4e49e2 Add populator helpers for a user's favorites
d07c1cbea4f Let tool_form_fill select several datasets for a data parameter
59c6ceb24ea Test favoriting a tool from its form
ae29edfd14d Test removing a favorite from the tool form
441ca8a91da Test that favoriting needs a login
b7c903a4ecc Test running a tool over multiple datasets
83ac2688773 Test filling a multiple data parameter with several datasets
```

## Verification

- `git diff 1256ddc445c 83ac2688773` is empty.
- `py_compile` passes on the Python files each of the 19 commits touches, at that commit.
- No tests were run: no browser, Galaxy server or client build. The intermediate commits were not exercised beyond compiling.
- Nothing was pushed. The local branch has diverged from `jmchilton/selenium_tool_form_tests` and needs a force push.
