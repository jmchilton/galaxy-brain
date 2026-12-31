Run via Fable 5.2 at unspecified effort.

Two refactorings of existing code that sat after the helper and feature commits were moved ahead of them, one of them rewritten so the feature no longer adds a helper a later commit removes; the tree is byte-identical to the old HEAD (`a191602cac3` -> `d34e416bf23`, still 29 commits).

## What changed

The branch now reads: baseline tests, two test-framework fixes, eight commits that only rework existing code, seven commits that add helpers or use them in existing tests, eleven commits that each add one E2E test.

- **Read a data parameter's selection through tool_form_selected_data** moved from after the multiple-datasets feature to before the `ToolFormFiller` refactor (`43a0d4a64db` -> `83e1ff88a4b`). It used to remove `_assert_selected(path, label, exact=...)`, which the filler refactor added and the feature extended. It now replaces the inline read `dev` already has in `_select_data_by_hid` and adds `tool_form_selected_data`. Its message was rewritten to describe that.
- **Separate a data field's mode from its selection in ToolFormFiller** (`e96d58b4374` -> `df0ccfb5ef7`) no longer adds `_assert_selected`. The hid check keeps `dev`'s "not hid 3" message. Its message lost the clause about `_assert_selected`.
- **Let tool_form_fill select several datasets for a data parameter** (`d493f793430` -> `efeaba1dbb4`) adds the label check in its final form, `assert value in selected`, with no `exact` flag. Message unchanged.
- **Upload a test's datasets through one helper in test_tool_form** moved from last before the tests to the end of the refactor group (`cca69fdca11` -> `499c956a036`). It only rewrites three existing tests; content unchanged.

The other commits kept their content and messages. The sixteen after the filler refactor have new ids because their parents changed. Every commit kept its author, author date and trailers.

## Left as it was

- "Switch a workflow step's tool version through tool_form_select_version" reworks existing workflow editor tests, but needs the helper, so it stays after "Add tool_form_select_version".
- "Add tool_form_version" also rewrites `test_rerun_with_non_latest_version` to call `tool_form_wait_for_version`, which "Add tool_form_select_version" adds. The rewrite could move there; it is small and the commit message covers it.
- "Add a target for a tool's favorite star in the tool panel" is one navigation.yml line used by the last test. It could fold into the favoriting helpers commit.

## Not behavior-neutral

As in the original commits:

- `tool_form_selected_data` strips each label and retries while the select re-renders; the inline read did neither.
- `total_disk_usage` fails through `assert_status_code_is_ok` instead of `raise_for_status`, and no longer asserts the key is present before reading it.
- `_clear_multiselect_tags` loops until no tag is left instead of at most 20 times.

## Final history

```
b1182dbeb36 Baseline tests: assert_disabled on an enabled element, clear() on a filled input
d3bad635dc7 Count aria-disabled as disabled in Selenium's assert_disabled
4900fecab2c Leave an empty input alone in PlaywrightElement.clear
901315609cf Add tool_panel_search
8f579c806fe Read the current user through one populator helper
c72a805bd28 Find the panel's top-level favorites through navigation.yml
51c78d90515 Find the tool form's data mode buttons by data attributes
d035da82097 Find the data select's toggle and search box through navigation.yml
83e1ff88a4b Read a data parameter's selection through tool_form_selected_data   (moved earlier, rewritten)
df0ccfb5ef7 Separate a data field's mode from its selection in ToolFormFiller   (rewritten)
499c956a036 Upload a test's datasets through one helper in test_tool_form      (moved earlier)
6671717121f Add tool_form_select_version
e53a44c20e7 Add helpers for favoriting a tool from its form and filtering the panel to favorites
8b1930575c2 Add populator helpers for a user's favorites
efeaba1dbb4 Let tool_form_fill select several datasets for a data parameter     (rewritten)
3a2ab346274 Add tool_form_version
7a6618a9bf9 Add a target for a tool's favorite star in the tool panel
70df474f057 Switch a workflow step's tool version through tool_form_select_version
502e2471b15 Test favoriting a tool from its form
04b1b4b2bb3 Test removing a favorite from the tool form
ba447284c3a Test that favoriting needs a login
4d08f473c8d Test running a tool over multiple datasets
eac879220d3 Test filling a multiple data parameter with several datasets
e19292c1f87 Test the tool form's newer version badge
6fe182a1122 Test that a rerun restores several datasets in a multiple data parameter
82a7f37840e Test a list fill that names a dataset by its option label
b0c0fd8ea20 Test running a multiple data parameter over a collection in one job
fce5f8e66f9 Test that Run is disabled until a required dataset is available
d34e416bf23 Test favoriting a tool from its star in the tool panel
```

## Verification

- `git diff a191602cac3 d34e416bf23` is empty; both have tree `1908596ced7`.
- The tree after "Switch a workflow step's tool version..." (`70df474f057`) equals the old tree at `cca69fdca11`, so the eleven test commits applied unchanged. Each adds one `test_` method to `lib/galaxy_test/selenium/test_tool_form.py` and nothing else.
- `py_compile` and `ruff check` pass on the Python files each of the 29 commits touches, at that commit.
- Subject, author and trailers match the old history commit for commit.
- No tests were run: no browser, Galaxy server or client build. The intermediate commits were not exercised beyond compiling and linting.
- Nothing was pushed. The local branch has diverged from `jmchilton/selenium_tool_form_tests` and needs a force push.
