Run via Fable 5.2 at default effort.

The review found no structural problem and eleven naming and one-mechanism-per-concept points; all but two small ones were applied.

## Not acted on

- **Converting `test_histories_list.py` and `upload_activity_helpers.py` to the new helpers** (finding 9). They work, and they aren't this branch's tests.
- **Splitting the `test_logout` commit** (finding 11). It stays one commit: the selectors it drops are the ones the old assertion was the last user of.

## Acted on

1. The More panel is found one way, through `data-activity-id="settings"` on the side panel; the extra class is gone and `SettingsPanel.vue` is out of the diff.
2. The selector subgroup is `activity_bar.more_panel`, matching the `more` button and the helpers.
3. `activity_bar_reset` lost both parameters; `activity_bar_click_reset` opens the dialog for the cancel case.
4. Two test helpers say "listed as shown" and "listed as hidden" instead of reading the opposite action's star.
5. `open_panel` became `panel_for`, and `open` became `open_activity`.
6. The masthead tests moved to a new `test_masthead.py`; `test_login.py` is out of the diff.
7. `data-active` was removed (Codex raised it too).
8. `_home_with_own_bar` became `_home_and_wait_for_user_bar`.
10. The three readability points in `test_activity_bar.py`.
11. Two commit bodies were updated.

## Details

# Thermo-nuclear code quality review: selenium_activity_bar_tests

Reviewed `git diff origin/dev...HEAD` (20 commits, 17 files, +394/-33) in
`/home/ubuntu/projects/worktrees/galaxy/branch/selenium_activity_bar_tests`. Read-only: no
edits, no commits, no browser runs. Sibling hunk positions were read from the local
`jmchilton/selenium_tool_form_tests` (2026-12-31 23:02 UTC) and
`jmchilton/selenium_interactive_tool_tests` refs without fetching, so they may be stale.

## Verdict

No structural regression and no blocker. The helpers sit at the right layer, the test file
is small and readable, and the inert attributes are mostly in line with the client's
conventions. The findings below are about having one name and one mechanism per concept:
the branch currently has two ways to find the settings panel, two words for it, and a
helper with two mode parameters that a split removes. None needs product behavior to change
and none touches a region the sibling branches edit.

Waived on purpose: `navigates_galaxy.py` is 4,481 lines, far past the 1k rule, and the
branch adds 48. The class docstring (lines 322-327) makes prefixed methods in this class the
documented convention, and the only other pattern in the package
(`UsesUploadActivity(NavigatesGalaxy)`) would stop `upload_activity_helpers.py` and
`test_upload_activity_collection.py` from calling `activity_bar_open_more`. Decomposing the
class is not this branch's job.

## Findings, ranked

### 1. Medium: two inert mechanisms identify the same panel; one can be deleted

- `client/src/components/Panels/SettingsPanel.vue:50` adds `class="activity-settings-panel"`.
- `client/src/components/ActivityBar/ActivityBar.vue:482` adds
  `:data-activity-id="activityStore.toggledSideBar"` on the side `FlexPanel`.
- `client/src/utils/navigation/navigation.yml:107` and `:112-116`.

`SettingsPanel` renders only while `isActiveSideBar('settings')` (ActivityBar.vue:495), in
the analysis bar and the workflow editor alike. So `activity_bar.settings._`
(`.activity-settings-panel`) and `activity_bar.open_panel(id="settings")`
(`.flex-panel[data-activity-id="settings"] .activity-panel`) are the same element. The
class arrived first; the attribute arrived later in polish and made it redundant.

Recommended change: drop the class and take `SettingsPanel.vue` out of the diff. Define the
group from the attribute:

```yaml
  settings:
    selectors:
      _: '.flex-panel[data-activity-id="settings"]'
      search: '.flex-panel[data-activity-id="settings"] [data-description="filter text input"]'
      clear_search: '.flex-panel[data-activity-id="settings"] [data-description="reset query"]'
      reset: '.flex-panel[data-activity-id="settings"] [data-description="restore factory settings"]'
      no_matches: '[data-description="no matching activities"]'
```

`_ensure_panel_open` only needs visibility, so `activity_bar_open_more` is unchanged. Update
the body of commit 471f0c8bc32 ("and the panel a class"). This also answers the earlier
review's point that a title-based selector would be a text selector: the attribute is an id.

Why this is only medium: the class is harmless and direct. The case for removing it is one
fewer client file and one fewer concept, not a defect.

### 2. Medium: three words for one thing (`more`, `settings`, `Options`)

- `navigation.yml:103` `activity_bar.more` is the button, `:110-120` `activity_bar.settings`
  is the panel it opens.
- `navigates_galaxy.py:1913` `activity_bar_open_more` opens `activity_bar.settings._`;
  `:1944` `activity_bar_more_listed_ids` reads `activity_bar.settings.items`.
- Tests: `test_search_more_panel`, `test_open_activity_from_more_panel`, "More panel" in
  every docstring, and the docstring at `:1914` and the yml comment at `:109` both have to
  add "(Options in the workflow editor)".

A reader has to learn that `settings` is the More panel and that More is called Options in
the editor. The stable name is `settings`: the button id is `#activity-settings`, the store
key is `'settings'`, the components are `ActivitySettings.vue` and `SettingsPanel.vue`, and
finding 1 would make the selector `data-activity-id="settings"`. "More" is a label that is
already wrong in one of the two places the helper is used.

Recommended change (pick one, apply everywhere):

- Preferred: name the helpers after the stable id: `activity_bar_open_settings`,
  `activity_bar_settings_listed_ids`; docstrings say "the settings panel (titled More in the
  analysis view, Options in the workflow editor)" once. Keep `activity_bar.more` for the
  button if the extracted rename commit should stay as extracted, or make it
  `settings_button`.
- Cheaper: keep the helper names and rename the yml subgroup `settings` to `more_panel`.

Either way the helper name and the selector group it drives should share a word.

### 3. Medium: `activity_bar_reset(confirm, screenshot_name)` has two mode parameters that a split removes

`navigates_galaxy.py:1932-1941`. The helper clicks Reset and also answers the dialog, so it
needs `confirm: bool` to choose the answer and `screenshot_name` to take a picture between
the two halves. `confirm=False` has one caller (`test_activity_bar.py:91`) and
`screenshot_name` has one (`:95`). No other helper in the file takes a `confirm` flag; the
other eleven confirm-dialog users click `ok_button` or `cancel_button` directly.

Recommended change:

```python
def activity_bar_click_reset(self) -> None:
    """Click Reset in the settings panel, which asks for confirmation."""
    self.activity_bar_open_more()
    self.components.activity_bar.settings.reset.wait_for_and_click()
    self.components.confirm_dialog.ok_button.wait_for_visible()

def activity_bar_reset(self) -> None:
    """Reset the Activity Bar to its defaults."""
    self.activity_bar_click_reset()
    self.components.confirm_dialog.ok_button.wait_for_and_click()
    self.components.confirm_dialog._.wait_for_absent_or_hidden()
```

`test_reset_restores_default_activities` then calls `activity_bar_click_reset()`, takes its
own screenshot, and clicks `cancel_button` itself, as `test_sign_out.py:14` does. Both
parameters and the `button = ... if confirm else ...` line disappear.

### 4. Low-medium: state is asserted through the opposite action's selector

- `test_activity_bar.py:111-112`: `settings.hide(id="libraries").wait_for_visible()` means
  "Libraries is on the bar".
- `:118-119` and `:175-176`: `settings.show(id="libraries").wait_for_visible()` means
  "Libraries is off the bar".

Each is preceded by `self.activity_bar_open_more()`. The reader has to invert the verb to
get the meaning, and the pair is repeated three times.

Recommended change: name the state, not the button. Either add selectors
`settings.shown_item` / `settings.hidden_item` that alias the same CSS, or add two private
helpers to the test class:

```python
def _wait_for_settings_to_list_as_shown(self, activity_id): ...
def _wait_for_settings_to_list_as_hidden(self, activity_id): ...
```

each doing the open and the wait. Keep them in the test file until a second file needs them.

### 5. Low-medium: selector names in the `activity_bar` group read as actions

`navigation.yml:99-120`.

- `open_panel` sits next to `close_panel`. `close_panel` is a button to click; `open_panel`
  is not a button, it is "the panel while activity `${id}` has it open". The comment at
  `:106` exists because the name misleads. Rename to `panel_of` (or `panel_for`), which also
  pairs with `panel`.
- `settings.open` is the button that runs an activity from the list. Next to `hide` and
  `show` it reads as "open the settings". Rename to `run` or `item_open`.
- `settings.items` is the only plural; fine, but with finding 1 applied the scoping
  inconsistency the expansion review noted (four selectors prefixed, four not) should be
  settled one way. `.activity-settings-item` is unique, so leaving those four unprefixed and
  prefixing only the generic `data-description` ones is a defensible rule; say so in the
  comment at `:109`.

The `about` group (`:94-96`) is consistent with the file's other one-selector groups
(`confirm_dialog`, `citations`, `dataset_details`). No change.

### 6. Low-medium: three masthead tests live in `TestLogin`

`lib/galaxy_test/selenium/test_login.py:15-49`. `test_masthead_help_opens_about` has nothing
to do with logging in, and the other two are about the masthead's two states. There is no
`test_masthead.py`; the masthead is otherwise touched only from `test_registration.py`
(`test_logout`) and `test_data_source_tools.py`.

Recommended change: a new `lib/galaxy_test/selenium/test_masthead.py` with `TestMasthead`
holding the three tests, one commit each as now. A new file cannot conflict with either
sibling branch. `test_logout` stays where it is.

### 7. Low: `data-active` renders `"false"`; the client's convention is to omit

`client/src/components/ActivityBar/ActivityItem.vue:85`. `:data-active="isActive"` writes
`data-active="false"` on every inactive item. The client's other boolean test attributes are
present-or-absent: `:data-busy="isBusy || undefined"` (RemoteFilesUpload.vue:613),
`:data-loading="loadingWorkflow || undefined"` (Workflow/Editor/Index.vue:1657),
`:data-filter-pending="filterPending ? 'true' : undefined"` (FormSelect.vue:283), and this
branch's own `ActivityBarHeader.vue:38`.

Recommended change: `:data-active="isActive || undefined"`. The selector at
`navigation.yml:101` keeps working as written.

On the names themselves:

- `data-activity-id` is consistent with `data-tool-id`, `data-history-id`, `data-panel-id`,
  `data-job-id` and `data-invocation-id`. Using it on both the settings row and the side
  panel is right: both mean "this belongs to activity X". On the panel it can hold
  `settings`, `admin` and `notifications`, which are not store activities, but the bar
  already treats them as ids (`#activity-settings`, `#activity-admin`), so `item(id=...)`
  and `open_panel(id=...)` stay aligned.
- `data-active` has no precedent (it is the only `data-active` in `client/src`), and it
  duplicates the `nav-item-active` class on the same element. The polish step chose it over
  the class deliberately, to keep tests off styling classes. That is defensible; I would not
  reopen it, only fix the `"false"` rendering.
- The attribute reaches `.flex-panel` by attribute fallthrough onto a component whose root
  is a `v-if`/`v-else` pair. It works, but nothing in `FlexPanel.vue` shows that a test
  depends on it. A one-line comment at `ActivityBar.vue:482` ("for tests: which activity has
  the panel open") would stop someone deleting it as unused.

### 8. Low: `_home_with_own_bar`, and three idioms for "the bar is ready"

`test_activity_bar.py:203-207`. Staying private is right while it has one consumer. Two
points:

- The name does not say what it waits for. `_home_and_wait_for_user_bar` or
  `_home_with_saved_bar_loaded` says it; the comment at `:205` then only has to give the
  reason.
- The codebase now has three ways to wait for a settled bar: this helper (logged-in masthead
  plus the More button), `upload_activity_helpers.py:656-657` (`home()` then
  `tools.activity.wait_for_visible()`), and the retry in `_ensure_panel_open`. The expansion
  review already found the second is not proof that the user's bar has loaded. When a second
  test file needs this, promote this helper to `NavigatesGalaxy` as
  `activity_bar_wait_for_loaded` and point the upload helper at it, instead of adding a
  fourth. Nothing to change now; worth one line in the debrief.

### 9. Low: consumers for the new helpers that were not converted

- `wait_for_path`: `lib/galaxy_test/selenium/test_histories_list.py:163-166` and `:211-215`
  do `sleep_for(UX_RENDER)` then `assert "/histories/view_multiple" in self.current_url`.
  That is exactly the unawaited check the helper replaces. Check first that the bulk "open
  in multiview" route carries no query string, since `wait_for_path` matches exactly. If it
  does not, convert both in commit cf1c1277099. The other `current_url` asserts in the suite
  compare query strings or ids and are not candidates.
- `activity_bar_open_more`: `upload_activity_helpers.py:111-116` still clicks
  `activity_bar.more` directly, then the Upload row. Calling
  `self.driver_wrapper.activity_bar_open_more()` inside the existing `is_displayed` guard
  would give it the same retry. Optional: it changes a helper that many upload tests run
  through, so only do it if those tests can go to fork CI.
- `wait_for_path` itself is at the right layer: it needs `build_url`, which `NavigatesGalaxy`
  owns, and `has_driver.py` is edited by a sibling. Its docstring at `:390` is one very long
  line; wrap it.

### 10. Low: small readability points in `test_activity_bar.py`

- `:24` `test_hide_and_show_activity` ends on `self.activity_bar_show("libraries")`. The
  assertion is inside the helper, so the last line reads as cleanup. Add
  `libraries.wait_for_visible()` after it, or a short comment that the helper waits for the
  item.
- `:220-233` reuses the loop variable `shown` for two different lists
  (`for shown in [...]`, later `for shown in logged_in_only`), and uses `not_shown` between
  them. Name the first list (`anonymous_activities`) and loop with `activity_id` in all
  three.
- `:125-134` checks the tool panel twice by two selectors (`toolbox` and
  `open_panel(id="tools")`). One is enough for "the tools panel is open"; keep
  `open_panel(id="tools")`, which is what the test is about.
- `activity_bar_hide` and `activity_bar_show` (`navigates_galaxy.py:1918-1930`) are near
  copies. Leave them: merging them would need a boolean, which is worse than ten duplicated
  lines.
- Comments are good: they give reasons (`:46`, `:52`, `:73`, `:167`, `:190`, `:198`, `:218`)
  and not narration.

### 11. Low: commit structure

- 7f29c33adf1 "Make test_logout check the masthead, and drop three dead selectors" does two
  things. `masthead.username` belongs with the `test_logout` fix. `masthead.workflow` is
  unrelated cleanup, and `preferences.activity_expand` is the leftover half of the rename in
  e40529ca59a. Move `activity_expand` into e40529ca59a and either give `masthead.workflow`
  its own "Remove unused selector" commit or say in the subject that it is incidental.
- 471f0c8bc32 carries client attributes, yml and Python helpers together. That is fine under
  "helpers first", but its body needs rewording if findings 1, 2 or 5 are taken.
- 1e092187917 and cf1c1277099 have no body. One sentence in cf1c1277099 on why the deleted
  comment block in `test_upload_activity_collection.py` is no longer needed (the retry in
  `activity_bar_open_more` covers the `sync()` race it described) would save a reviewer the
  question.
- Order is right: two renames, helpers, conversions of existing tests, then one test per
  commit.

## Already recorded elsewhere, not repeated as findings

- The dead chain `workflow_editor_click_option` / `workflow_editor_click_options` /
  `workflow_editor_options_menu_element` (`navigates_galaxy.py:1739-1759`; `.activity-settings`
  matches nothing in the client) was found by the implementation review and left alone. It
  is a second, broken way to open the panel `activity_bar_open_more` opens, and the class
  docstring at `:326-327` cites it as the naming example, so removing it is its own change.

## Sibling-merge notes for the recommendations

From the local refs: `selenium_tool_form_tests` edits `navigates_galaxy.py` around lines
1687, 2460, 2709-2730, 2905 and 2941, and `navigation.yml` around 606, 1088-1180 and 1578.
`selenium_interactive_tool_tests` edits `navigates_galaxy.py` at 3600 and `navigation.yml`
at 154-413. No recommendation above touches those regions: findings 1, 2, 5 and 7 stay in
`navigation.yml:94-120`, `navigates_galaxy.py:1913-1946` and the ActivityBar components;
finding 6 is a new file. `_ensure_panel_open` itself is not changed by the sibling (its
hunks at 2709 and 2723 are in `tool_open`, just above). Re-run the `git merge-tree` check
after any of these, with a fresh fetch.
