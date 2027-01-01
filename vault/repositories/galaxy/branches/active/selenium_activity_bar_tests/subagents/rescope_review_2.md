The review of the second expansion found nothing blocking; nine of its ten points were applied.

## Not acted on

- **Renaming `test_keyboard_activation`** (point 8). It tests what Enter does on a focused activity, and says so in its body.

## Details

# Review of the second scope expansion: selenium_activity_bar_tests

Reviewed `a136bd132d6..a466a9318f8`, the reload check folded into e8cc3fc5294, and
`git diff selenium_activity_bar_tests_alt_first_expansion HEAD` (3 files, +152) in
`/home/ubuntu/projects/worktrees/galaxy/branch/selenium_activity_bar_tests`. Read-only: no
edits, no commits, no browser runs, so nothing below was confirmed by running a test on
either backend. `ruff check` passes on both test files. A fresh
`git merge-tree` against `jmchilton/selenium_tool_form_tests` reports 0 conflicts.

## Verdict

No blocker. The five tests assert real behavior, each has a positive control for its
negative assertions, none uses a pixel constant, and none depends on the default password
or on a user the class did not log in. Four things are worth changing: one assertion that
does not guard what its comment says, one duplicated helper, one observable, and selector
conventions that differ inside one group.

## Findings, ranked

### 1. Medium: "no card is marked" is asserted only for a card that could not be marked

`lib/galaxy_test/selenium/test_activity_bar.py:225-226`.

```python
# no graph is open yet, so no card is marked
panel.current_history_card(history_id=chosen_id).assert_absent()
```

The behavior behind this is in `client/src/components/Panels/HistoryGraphPanel.vue:23-27`:
the panel passes `null` so `HistoryScrollList` does not fall back to the store's current
history (`HistoryScrollList.vue:66-68`). The regression to catch is the fallback, and the
fallback would mark the user's *current* history. `chosen_id` and `other_id` come from
`dataset_populator.new_history`, and as far as I read `services/histories.py:create`, an
API create does not switch the current history. So the current history is a third card,
and this line passes with or without the fallback.

Recommended change: add a selector for any marked card and assert on it.

```yaml
      # the card of whichever history has its graph open
      any_current_history_card: '.flex-panel[data-activity-id="historygraph"] .g-card-current'
```

```python
panel.any_current_history_card.assert_absent()
```

Line 232 (`current_history_card(history_id=other_id).assert_absent()`) is fine as it is:
the positive check on line 231 is its control.

### 2. Medium: `_home_and_wait_for_user` is a second copy of `_home_and_wait_for_user_bar`

`lib/galaxy_test/selenium/test_panels.py:74-78` and
`lib/galaxy_test/selenium/test_activity_bar.py:255-259` have the same three lines under two
names, and `test_activity_bar.py:297-301` (`TestAnonymousActivityBar`) spells the same wait
inline. The earlier strict review said to promote the helper when a second file needed it.
That is now.

What the helper actually waits for is not the bar: it is the point where the client's
user-scoped local storage (`useUserLocalStorage`: the bar's activities, the open side
panel, `sidePanelWidth`) belongs to the logged-in user. Name it for that.

Recommended change, in commit 417070ccb6d, next to `home()` in
`lib/galaxy/selenium/navigates_galaxy.py` (line 443; the siblings' hunks start at 1687):

```python
def home_and_wait_for_user(self) -> None:
    """Open the root page and wait for the logged-in user's own Activity Bar and panels.

    Until the user loads, the bar, its open side panel and the panel widths are the defaults.
    """
    self.home()
    self.wait_for_logged_in()
    self.components.activity_bar.more.wait_for_visible()
```

Delete both private copies and use it in the anonymous test after `register()`.
`test_collapse_and_expand_history_panel` does not need it (collapse is not stored); plain
`self.home()` plus the existing `history_panel.wait_for_visible()` says less and is enough.

### 3. Medium-low: `--width` is the value the component binds, not the width the user gets

`lib/galaxy_test/selenium/test_panels.py:80-85`. `_side_panel_width` regex-parses the
inline `style` of `#left` for `--width: Npx` (`FlexPanel.vue:99`). Two costs:

- It checks the model, not the layout. If `.flex-panel { width: var(--width) }`
  (`FlexPanel.vue:162`) stopped applying, the panel would not move and the test would pass.
- It is tied to how FlexPanel happens to spell its style string.

`WebElementProtocol.value_of_css_property` exists on both backends
(`web_element_protocol.py:80`, `playwright_element.py:216`) and
`test_workflow_editor.py:2682` already reads `width` with it.

Recommended change:

```python
def _side_panel_width(self) -> float:
    """The rendered width in pixels of the Activity Bar's side panel."""
    width = self.components._.left_panel.wait_for_visible().value_of_css_property("width")
    return float(width.removesuffix("px"))
```

This removes `import re` and the assert inside a polled function. The equal-step assertion
(`widest - wider == wider - initial_width`) should still hold exactly, since the panel does
not shrink (`flex-shrink: 0`) and the steps are whole pixels; if a backend reports a
fractional width, compare with `pytest.approx`. If this turns out not to be stable on one
backend, keep `--width` and say why in the docstring.

### 4. Medium-low: two ways to scope a side panel inside one selector group

`client/src/utils/navigation/navigation.yml:127-132`. `activity_bar.more_panel` starts
every selector from `.flex-panel[data-activity-id="settings"]`, the attribute this branch
added, and its comment says so. Its new sibling `activity_bar.history_graphs_panel` starts
from `[data-description="History Graphs"]`, which is the panel's title passed through
`ActivityPanel.vue:26`. There is precedent for the title form (`:830` "Select Histories",
`:1690` "Workflow Invocations"), but it is a text selector, and the branch's own rule and
mechanism are the other one.

Recommended change:

```yaml
  # the panel the History Graphs activity opens
  history_graphs_panel:
    selectors:
      _: '.flex-panel[data-activity-id="historygraph"]'
      history_card: '.flex-panel[data-activity-id="historygraph"] #g-card-history-${history_id}'
      # the card of the history whose graph is open
      current_history_card: '.flex-panel[data-activity-id="historygraph"] #g-card-history-${history_id}.g-card-current'
```

`_` is not used by the test (it uses `panel_for(id="historygraph")`); either use it there or
drop it.

### 5. Low-medium: `_.right_panel_expand` is named for the generic panel and selects the history button

`navigation.yml:25-27`. The name sits in the `left_panel_* / right_panel_*` family, which
are FlexPanel parts, but the selector is `.history-expand-button`, which `Analysis.vue:111`
puts in the slot. The comment has to correct the name. The chat panel is also a right
FlexPanel and has the default button, so "right panel expand" is not one thing.

Recommended change: name what it is, e.g. `history_panel_expand: '.flex-panel-closed.right .history-expand-button'`
in the same `_` block (the `history_panel` component has no top-level `selectors` map to
hang it on), and drop the comment. Also move `right_panel: '#right'` up beside
`right_panel_drag` so the block reads left, left parts, right, right parts.

`activity_bar._` and `_.right_panel` are fine: both reuse an existing attribute or id, and
`#right` mirrors `left_panel: '#left'`.

### 6. Low: the Tab from the drag handle is acceptable, but say what it depends on

`test_panels.py:22-24`. The comment is accurate: `.collapse-button` has `--width: 0px`
until hover, `.show` or `:focus` (`FlexPanel.vue:204-219`), so a plain click cannot reach
it. Tab works on both backends because `press(..., element=)` focuses by script and then
sends the key (`has_driver.py:469-471`, `has_playwright_driver.py:778-779`). The dependence
on DOM order is local: the handle and the button are adjacent siblings in one template
(`FlexPanel.vue:101-125`), not an order across components. I would keep it.

The alternative with no order dependence is the mouse path: `self.hover_over(right_panel_drag)`
and wait for the button, which appears after 600 ms and lingers 500 ms
(`FlexPanel.vue:62-63`). That trades an order dependence for a timing one and is worse.

Recommended change: none to the mechanics. Make the comment name the component, e.g.
"FlexPanel renders the collapse button right after the drag handle, with no width until it
has focus".

### 7. Low: `test_hide_panels_and_masthead` cannot tell the two parameters apart

`test_panels.py:55-72`. Both parameters are always sent together, so a client that hid
everything on either one would pass. They are read in different places
(`usePanels.ts:8`, `App.vue:213`). The combined form is what the window manager sends
(`windowManagerStore.ts:46`), so the test is honest about its name; the gap is only worth
closing if it is cheap.

Recommended change (optional): two more page loads,
`about?hide_panels=true` (masthead visible, bar and `#right` absent) and
`about?hide_masthead=true` (the reverse), in place of the plain `about` load; together they
are still the positive control for every selector.

The absence checks are not vacuous in timing terms: the masthead renders with the app shell
and the bar and history panel render in the same component as the router view, so all
three would be in the DOM by the time `.about-galaxy` is visible.

### 8. Low: `test_keyboard_activation` proves Enter, not reachability

`test_activity_bar.py:236-253`. Focus is placed by script, so an item that lost its tab
stop would still pass. The item is a `BLink` (`ActivityItem.vue:87`), so Enter is the
browser's native link activation; the test would fail if the item became a non-interactive
element, which is the regression worth having. Fine as scoped. If the name should promise
less, `test_enter_activates_activity` does.

### 9. Low: `_wait_for_side_panel_width(is_expected, description)`

`test_panels.py:87-94`. A predicate plus a description string, called four times with
lambdas. `width > initial_width` accepts any growth, and the step is then checked
separately. Two plain helpers read better and drop the lambdas:
`_wait_for_side_panel_width_to_change(from_width) -> width` and
`_wait_for_side_panel_width(expected)`; the test then asserts `wider > initial_width`
itself. Also, `_side_panel_width` asserts inside the polled function, so a transient miss
raises out of the wait rather than retrying (goes away with finding 3).

### 10. Low: commits

- Order is right: the five commits are one test each, after the first expansion's tests,
  and each carries its own selectors. `about._` moved into a466a9318f8, its first user, and
  f685f890ec4 still works after it. 3aeb6ec00a9 does not import `re` early.
- All five have empty bodies. Two would save a reviewer a question: 3aeb6ec00a9 (why Tab
  from the drag handle) and a846f698678 (why `--width`, or after finding 3 nothing).
- e8cc3fc5294's subject does not mention the reload check that was folded in. Add a body
  line: "Also checks that the open panel survives a reload."
- If finding 2 is taken, the shared helper goes in 417070ccb6d and the private copy never
  appears in 25f0652e07c.

## Checked and fine

- No pixel constants: the resize test compares steps with each other, and the reload check
  compares against a measured value that differs from the default, so it cannot pass on the
  default width.
- Bounds: a fresh browser starts at 300 with a 50 step, inside FlexPanel's 200-800 clamp,
  so three presses never hit a limit.
- Registered-user setup: `ensure_registered` logs in once; no test logs in again with a
  password, and all state read is browser-local or created through the session's API.
- `wait_for_path(f"histories/{chosen_id}/graph")` is an exact path with no query, which is
  what the panel pushes (`HistoryGraphPanel.vue:34`).
- The reload check in `test_toggle_and_close_side_panel` (lines 149-152) waits for a state
  that differs from the default (tools panel), so it is not vacuous.

## Product observation, not for this branch

`HistoryGraphPanel.vue:27` highlights on any route with a `historyId` parameter, not only
the graph route its comment names (for example `/histories/:historyId/invocations` while
the panel is open). Cosmetic; recorded here only so it is not rediscovered.
