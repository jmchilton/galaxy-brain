Run via Fable 5.2 (claude-fable-5-2) at unknown effort.

# Strict quality review, second round

Nothing blocking and no structural regression. Of seven findings I acted on four and part of a fifth.

Acted on:

- **The versions-menu switch existed four times.** `workflow_editor_set_tool_version` now opens the step and calls `tool_form_select_version`, since the editor shows a step in the tool form's own card. The two tests that opened the menu themselves call it, and the duplicate `workflow_editor.tool_version_button` target is gone. This also settles Codex's finding that the editor helper had no completion wait.
- **`select_dropdown_item` returned a flag every caller asserted.** I first made it fail by itself. The E2E polish pass then gave the versions menu's items a `data-version` and a target, which left the helper without a caller, so it is back to what `dev` has.
- **`_assert_selected(..., exact=)` was two functions under one name.** `tool_form_selected_data` reads a data parameter's selected labels once, with a retry; the filler's two checks and the rerun test use it.
- **Dataset setup repeated in eight tests.** `_new_datasets(*contents)` uploads them and waits once. Seven tests use it; the label test names its first dataset and keeps its own lines.
- **A hand-rolled read of the header's version in `test_workflow_editor.py`** became `tool_form_wait_for_version("0.2")`. `tool_form_version` stays: the badge test reads the latest version with it in place of hard-coding `0.2`.

Not acted on:

- **`tool_panel_show_favorites` is a pass-through.** It is the helper name the standing branch's tests already call, and it pairs with `tool_form_toggle_favorite`.
- **Favorites tests split across two classes; move them to `test_tool_favorites.py`.** The split follows the file's anonymous and logged-in classes, and the review found nothing wrong with where they are.

The Tool Shed test that now goes through `workflow_editor_set_tool_version` (`test/integration_selenium/test_workflow_repository_tool_update.py`) can't run locally.

<details>
<summary>Full review</summary>


# Thermo-nuclear code quality review, second round

Reviewed `git diff origin/dev...HEAD` at `a9e6a9d9b0e` (27 commits, 15 files, +406 -106) in `/home/ubuntu/projects/worktrees/galaxy/branch/selenium_tool_form_tests`, with extra attention to `git diff 83ac2688773..HEAD`. Read only: no browser tests, servers or client builds. `ruff check` passes on `lib/galaxy/selenium`, `test_tool_form.py` and `populators.py`. Every behavioural claim comes from reading code; none was run.

I formed these findings before reading the earlier reviews, then dropped what was already fixed or declined with a reason I accept (splitting `navigates_galaxy.py`, column-select preference, fresh-user favorites, `tool_form_toggle_favorite`'s string flip, navigation.yml fragment repetition, `_enter_data_mode`'s callable parameter, `self.page.locator(target.selector)`).

**Verdict: no structural regression, nothing blocking.** The branch still moves hand-rolled selectors and API calls behind targets and helpers. Seven findings remain. The first three are real missed simplifications where one helper would delete code at several sites; the rest are small.

## Findings, by priority

### 1. The versions-menu switch is written four times; `workflow_editor_set_tool_version` should be `tool_form_select_version` plus opening the node (high confidence in the duplication, medium-high that the wait holds in the editor)

- `lib/galaxy/selenium/navigates_galaxy.py:1684-1688` `workflow_editor_set_tool_version`: click `workflow_editor.tool_version_button`, `assert self.select_dropdown_item(f"Switch to {version}")`.
- `lib/galaxy/selenium/navigates_galaxy.py:2893-2897` `tool_form_select_version`: click `tool_form.tool_version_button`, the same assert, then `tool_form_wait_for_version`.
- `lib/galaxy_test/selenium/test_workflow_editor.py:1354-1356` and `test/integration_selenium/test_workflow_repository_tool_update.py:41-43`: the same two lines inline, after clicking the node.

The two `tool_version_button` targets are the same selector, `.tool-versions` (`navigation.yml:1167` under `tool_form`, `:1577` under `workflow_editor`), and it is the same component: the editor's `FormTool.vue` renders `ToolCard`, which renders `FormCardSticky` and `ToolVersionsButton`. The header's `data-version` is there in the editor too; `test_workflow_editor.py:1375-1376` already reads `components.tool_form.tool_version` inside the editor, and `ToolFormFiller.fill` waits on it for editor steps.

Fix:

```python
def workflow_editor_set_tool_version(self, version, node=None):
    self.workflow_editor_ensure_tool_form_open(node)
    self.tool_form_select_version(version)
```

Then the two inline copies become `self.workflow_editor_set_tool_version("0.1+galaxy6", node="multiple_versions")` and `(... "0.1.1", node="compose_text_param")`. This also answers Codex's "no completion wait" finding from the same code rather than a second wait, and the `sleep_for(UX_RENDER)` after each switch in those tests (`test_workflow_editor.py:1350, 1358`, `test_workflow_repository_tool_update.py:45`) becomes a candidate for removal. `workflow_editor.tool_version_button` then has no user and can go.

What I could not check without a browser: that the editor's header shows the new `data-version` promptly after a switch for a Tool Shed tool (`test_workflow_repository_tool_update.py` needs a Tool Shed install). `test_editor_tool_upgrade_all_tools` reading `0.2` from the same span after an upgrade is the evidence that it does.

Declined before as "an existing helper for another form, outside this branch". I think that reason is wrong: it is the same form component and the same selector, and the branch already changed this helper's behaviour through `select_dropdown_item`. Leaving it means the repository has a waiting and a non-waiting copy of one action.

### 2. `select_dropdown_item` returns a bool that every caller asserts (high)

`lib/galaxy/selenium/navigates_galaxy.py:2401-2410`. All four callers in the repository are `assert self.select_dropdown_item(...), "<message>"`, three with the same message. The branch typed the return and added the docstring "False if it has none", which cements a contract nobody wants: a caller that forgets the assert silently clicks nothing.

Fix: let the helper fail itself, with the menu's items in the message, and return nothing.

```python
def select_dropdown_item(self, option_title: str) -> None:
    """Click the open dropdown's item reading ``option_title``."""
    ...
    titles = [" ".join(option.text.split()) for option in menu_options]
    assert option_title in titles, f"No dropdown item [{option_title}] among {titles}"
    menu_options[titles.index(option_title)].click()
```

With finding 1 applied there is one caller left, `tool_form_select_version`, and its assert line goes too.

### 3. "What does this data field show as selected" is read three ways; `_assert_selected(..., exact=)` is the symptom (high)

- `lib/galaxy/selenium/tool_form_filler.py:135-139` `_assert_selected(path, label, exact=False)`: a boolean that picks between two lambdas. Its two callers each always pass the same value (`:116` exact, `:133` prefix), so the flag is two functions sharing a name.
- `lib/galaxy_test/selenium/test_tool_form.py:486-493`: `test_rerun_restores_multiple_datasets` reads the same target, parses `element.text.split(":")[0]`, and wraps it in two nested closures to get retry behaviour.

The shared piece is the read, not the assert. Fix: one navigator method,

```python
@retry_during_transitions
def tool_form_selected_data(self, parameter: str) -> list[str]:
    """The labels a data parameter shows as selected, such as ``"3: reads.fq"``."""
    selected = self.components.tool_form.parameter_data_selected(parameter=parameter)
    return [element.text.strip() for element in selected.all()]
```

and each caller states its own condition in one line:

- label path: `assert value in selected, ...`
- hid path: `assert any(label.startswith(f"{hid}: ") for label in selected), ...`
- the rerun test: `self._wait_on(lambda: [l.split(":")[0] for l in self.tool_form_selected_data("f1")] == [...], ...)`, without `selected_hids`, `restored` or the inner `retry_call_during_transitions`.

`_assert_selected` and its flag disappear. If the filler keeps a private helper, make it `_selected_labels(path)`.

Smaller points in the same function group, fix only if touching it:

- `_fill_data` (`:91-108`) tests `isinstance(selection, list)` twice and `_as_hid` runs twice for a single value (once in `_fill_data`, again in `_select_data`). Normalising first (`items = selection if isinstance(selection, list) else [selection]`) and raising the `ValueError` inside the list branch right after `_enter_data_mode` would leave one test of each. Low.

### 4. Dataset setup in `test_tool_form.py` wants a helper; the branch already wrote it once inline (medium-high)

`history_id = self.current_history_id()` followed by two or three `self.dataset_populator.new_dataset(history_id, content="first\n", wait=True)` lines, then `self.home(); self.tool_open(...)`, now opens eight tests: three that were on `dev` (`:143-147`, `:272-276`, `:291-295`) and five added here (`:169-173`, `:186-191`, `:202-207`, `:219`, `:472-476`). `test_rerun_restores_multiple_datasets` already folded it into a generator expression, so the file has two spellings of one setup.

Fix: a private helper on the test class (or `_new_datasets` on a small mixin if `TestLoggedInToolForm` wants it):

```python
def _new_datasets(self, *contents: str) -> list[dict[str, Any]]:
    """Datasets holding ``contents`` in the current history, in hid order."""
    history_id = self.current_history_id()
    datasets = [self.dataset_populator.new_dataset(history_id, content=f"{c}\n") for c in contents]
    self.dataset_populator.wait_for_history(history_id, assert_ok=True)
    return datasets
```

`first, second, third = self._new_datasets("first", "second", "third")`. It also uploads in parallel and waits once, where the tests now wait for each upload in turn. Hids are assigned when the request is made, so order is kept. The by-label test needs `name="first.txt"` for one dataset and can keep its own call for that one or pass the name through.

Two of the new tests are close to copies: `test_tool_form_fill_multiple_data_parameter_runs_one_job` (`:185-198`) and `test_tool_form_fill_multiple_datasets_by_label` (`:201-211`) differ in one list item and one `name=`. With the helper they are short enough that sharing more is not worth it; without it, they are 22 lines of which 3 differ.

The commit order rule matters here: the helper would go in the helpers block and the three `dev` tests would be rerouted in that commit.

I am not repeating the hid-literal nit (declined; accepted).

### 5. `tool_form_version` is a one-caller helper; keep it only if it gets its second caller (medium)

`lib/galaxy/selenium/navigates_galaxy.py:2887-2891`, one caller: `test_tool_form.py:456`, `latest = self.tool_form_version()`. Since `tool_version_is` and `tool_form_wait_for_version` arrived, its four polling callers are gone.

It still earns something: the badge test does not hardcode `0.2` as the latest `multiple_versions`. But a second hand-rolled copy exists at `test_workflow_editor.py:1375-1376` (`tool_form.tool_version.wait_for_present()` then `get_attribute("data-version")` then `== "0.2"`), which hardcodes `0.2` anyway.

Pick one:

- Keep it, and that is defensible. Then route `test_workflow_editor.py:1375-1377` through `self.tool_form_wait_for_version("0.2")` (a wait, where it now reads once after `upgrade_all`), so no site reads the attribute by hand.
- Or delete it and write `self.tool_form_wait_for_version("0.2")` in the badge test, matching the editor test. One less method in a 4,388-line class.

I lean to keeping it: reading the latest version is what the test means. It is not a blocker either way.

### 6. `tool_panel_show_favorites` is a pass-through (medium-low)

`lib/galaxy/selenium/navigates_galaxy.py:2914-2916` is `self.components.tool_panel.show_favorites.wait_for_and_click()` and nothing else, with two callers, both in tests that already hold `tool_panel = self.components.tool_panel`. The anonymous test in the same file uses the target directly (`test_tool_form.py:250`). The target's name says what the helper's name says. Fix: delete the helper; `tool_panel.show_favorites.wait_for_and_click()` at `:906` and `:920`.

`tool_form_wait_for_version` is also one line, but it has four callers and pairs with `tool_form_select_version`; keep it.

### 7. Favorites tests are split across two classes in a file about the form (low)

`test_tool_form.py` was 1,076 lines on `dev` and is 1,254 now; the branch did not push it over 1,000. Four of the eleven new tests are about favorites, and they sit in two classes because one needs an anonymous user (`:245`, in `TestToolForm`) and three a registered one (`:894-941`, in `TestLoggedInToolForm`). `test_tool_panel_search.py` already holds the other favorites E2E test and the branch already edits it. A `test_tool_favorites.py` with an anonymous and a logged-in class would hold all five and take about 60 lines out of this file. Low, because nothing is wrong where they are; it is the cheapest decomposition available if the file is to stop growing.

## Checked, no finding

- **`_current_user` next to `user_id()`/`user_email()`** (`populators.py:1766-1776, 1838`). Two ways to get the current user's id now sit 70 lines apart. The first-round reason for not using `user_id()` (it lists users and asserts exactly one, so it fails for an admin) holds. Rebasing `user_id()` and `user_email()` on `_current_user()` is the right end state, but `user_id()` has about 40 call sites and it is not this branch's change.
- **`PlaywrightElement.clear`** guard: in the element wrapper, with baseline tests on both backends. A special case in a primitive, but it restores parity with Selenium rather than adding a mode.
- **`assert_disabled`**: Selenium and Playwright now agree. Playwright's per-element assert (`has_playwright_driver.py:411`) still has no message while Selenium's gained one; a one-line parity nit.
- **`tool_panel_search`**: extracted from `tool_open`, reused, comment explains the sleep.
- **`_select_data_by_hid` against `select_set_value`**: two drivers for one vue-multiselect, but both predate the branch, and the branch moved the filler's two raw CSS lookups to navigation.yml targets.
- **`tool_version_is`**: fine; `tool_version_in_state` would not read better.
- **Client diff**: four inert attributes and one extra value returned from a composable. No behaviour change.
- **Typing**: `Mapping[str, DataSelection]` for `data` is needed for a `dict[str, int]` argument to type-check; `values` staying `dict[str, Any]` is fine.
- **Security**: nothing seen.

## Approval bar

Met as the branch stands: no file crosses 1,000 lines because of it, no ad-hoc branching added to shared flows, no helper duplicating a canonical one that the branch introduced. Findings 1 to 4 are the ones I would act on; each deletes code at more than one site.

</details>
