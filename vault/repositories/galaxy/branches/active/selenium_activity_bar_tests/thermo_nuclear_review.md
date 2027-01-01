Run via Fable 5.2 at default effort.

The second strict review, on the twice-expanded branch, found eight points and no structural problem; six were applied.

The [first round](earlier_drafts/2/thermo_nuclear_review.md) was applied before the second expansion, and its changes held.

## Not acted on

- **`test_keyboard_activation` repeats a few toggle lines of `test_toggle_and_close_side_panel`** (point 7). The review itself says to leave it at two uses.

## Acted on

1. One `home_and_wait_for_user` helper on `NavigatesGalaxy` replaces three spellings of the same wait.
2. The resize test reads the rendered width with `value_of_css_property`, not a regex over the style attribute.
3. The History Graphs selectors are scoped by the panel's `data-activity-id`, like the More panel's; the uncalled root selector is gone.
4. The width helper that took a predicate and a label became two plain helpers.
5. `_.right_panel_expand` is now `_.history_panel_expand`.
6. The collapse test uses plain `home()`.
8. `test_panels.py` says "left panel" throughout.

## Details

# Thermo-nuclear code quality review, round 2: selenium_activity_bar_tests

Reviewed `git diff origin/dev...HEAD` (25 commits, 16 files, +588/-31) in
`/home/ubuntu/projects/worktrees/galaxy/branch/selenium_activity_bar_tests`, as it stands
after the first round was applied. Read-only: no edits, no commits, no browser runs. Items
the first round declined (converting `test_histories_list.py` and
`upload_activity_helpers.py`, splitting the `test_logout` commit) and the waived size of
`navigates_galaxy.py` are not raised again. The Apply Rules flatten test stays per the
scope evaluation.

## Verdict

No structural regression and no blocker. The first round's one-name-one-mechanism work
held: the More panel, the reset helpers and the masthead file are clean. The second
expansion reintroduced, in small, the same three kinds of problem the first round removed:
a copied helper, a second scoping mechanism beside the branch's own, and a helper with a
mode-like parameter. All are cheap to fix and none touches a sibling branch's region.

## Findings, ranked

### 1. Medium: one wait, three spellings, two names

- `lib/galaxy_test/selenium/test_activity_bar.py:255-259` `_home_and_wait_for_user_bar`
- `lib/galaxy_test/selenium/test_panels.py:74-78` `_home_and_wait_for_user`
- `lib/galaxy_test/selenium/test_activity_bar.py:297-301` the same three calls inline in
  `TestAnonymousActivityBar`

Round 1 left the helper private "until a second file needs it". A second file needed it and
got a copy under a different name with a different comment. This is the copy-paste the
review exists to stop, and the two names hide that the concept is one: the client's
user-scoped local storage has switched to the logged-in user.

Recommended change: one method on `NavigatesGalaxy`, beside `home()`
(`navigates_galaxy.py:443`), added in commit 417070ccb6d:

```python
def home_and_wait_for_user(self) -> None:
    """Open the root page and wait for the logged-in user's own Activity Bar and panels.

    Until the user loads, the bar, its open side panel and the panel widths are the defaults.
    """
    self.home()
    self.wait_for_logged_in()
    self.components.activity_bar.more.wait_for_visible()
```

Both private helpers go; 25 call sites change name only. The reason lives once, in the
docstring. (Pointing `upload_activity_helpers.py` at it was declined in round 1 and stays
declined.)

### 2. Medium: bespoke style parsing where the element protocol already has the call

`lib/galaxy_test/selenium/test_panels.py:80-85`. `_side_panel_width` reads the `style`
attribute and regex-matches `--width:\s*(\d+)px`. The canonical helper is
`value_of_css_property` (`web_element_protocol.py:80`, implemented for Playwright at
`playwright_element.py:216`, used for `width` at `test_workflow_editor.py:2682`). The
regex also couples the test to FlexPanel's inline style string rather than to the rendered
width, which is the thing a resize changes.

Recommended change:

```python
def _side_panel_width(self) -> float:
    """The rendered width in pixels of the Activity Bar's side panel."""
    width = self.components._.left_panel.wait_for_visible().value_of_css_property("width")
    return float(width.removesuffix("px"))
```

`import re`, the `or ""` fallback and the assert inside a polled function all disappear.
Unverified on either backend; if it is not stable, keep `--width` and document why.

### 3. Medium-low: `activity_bar.history_graphs_panel` does not use the mechanism the group defines

`client/src/utils/navigation/navigation.yml:111-132`. Three lines above the new subgroup,
`panel_for` is `.flex-panel[data-activity-id="${id}"] .activity-panel`, and `more_panel`
documents "every selector starts from the side panel the settings activity has open". The
new subgroup scopes by `[data-description="History Graphs"]`, the panel's title. The
product attribute this branch added for exactly this purpose is unused by the next panel to
need it.

Recommended change: scope all three selectors by
`.flex-panel[data-activity-id="historygraph"]`, and either use `history_graphs_panel._` in
`test_history_graphs_panel` in place of `panel_for(id="historygraph")` or delete `_`: at
the moment it is a selector with no caller.

### 4. Low-medium: `_wait_for_side_panel_width(is_expected, description)` is a predicate-and-label helper

`lib/galaxy_test/selenium/test_panels.py:87-94` with four call sites passing a lambda and
an English fragment that is spliced into a message ("to grow", "to grow again", "to shrink
by one step", "to be restored"). Two of the four predicates are `width == wider`; the other
two are "anything bigger than last time". That is two behaviors, not an open set.

Recommended change:

```python
def _wait_for_side_panel_width(self, expected: float) -> None:
    self._wait_on(
        lambda: self._side_panel_width() == expected,
        f"the side panel to be {expected}px wide",
        wait_type=self.wait_types.UX_TRANSITION,
    )

def _wait_for_side_panel_width_to_change(self, previous: float) -> float:
    return self._wait_on(
        lambda: (width := self._side_panel_width()) != previous and width,
        f"the side panel's width to change from {previous}px",
        wait_type=self.wait_types.UX_TRANSITION,
    )
```

The test then reads `wider = ...to_change(initial_width); assert wider > initial_width`,
and the direction is an assertion in the test instead of a lambda in a wait.

### 5. Low-medium: `_.right_panel_expand` carries a comment that contradicts its name

`navigation.yml:25-26`. The `left_panel_*` / `right_panel_*` names are FlexPanel parts. This
one selects `.history-expand-button`, which belongs to the history panel's slot content
(`Analysis.vue:111`), and needs a comment to say so. Rename it `history_panel_expand` and
drop the comment. Put `right_panel: '#right'` before `right_panel_drag`, mirroring
`left_panel` before `left_panel_drag`.

### 6. Low: `test_collapse_and_expand_history_panel` waits for state it does not use

`test_panels.py:15`. It calls the user-load helper, but collapse state is a local `ref` in
FlexPanel and nothing in the test is user-scoped. `self.home()` and the existing
`history_panel.wait_for_visible()` are the honest precondition. Small, but a helper called
where it is not needed teaches the next author that it is always needed.

### 7. Low: `test_keyboard_activation` repeats the first block of `test_toggle_and_close_side_panel`

`test_activity_bar.py:243-248` against `:137-141`: same five lines with `press(Key.ENTER,
element=...)` where the other has `wait_for_and_click()`. Not worth a shared helper for two
uses; do not let a third arrive (Space, or the close badge's Enter) without extracting
`_toggle_tools_panel(activate)`.

### 8. Low: `test_panels.py` as a home

A new 94-line file for FlexPanel and shell behavior is the right decomposition, and it
cannot conflict with either sibling. One naming point: `test_resize_side_panel_with_keyboard`
is about the Activity Bar's side panel while its siblings in the file are about the history
panel and the whole shell. The name says "side panel", the docstring of `_side_panel_width`
says "the Activity Bar's side panel", the selector says `left_panel`. Pick one word in the
file; `left_panel` matches the selectors and the file's title.

## Not findings

- `navigates_galaxy.py` gains 50 lines net; waived in round 1 and the additions are still
  prefixed, documented and adjacent.
- `test_activity_bar.py` is 302 lines, one class per user state, private helpers at the
  bottom. Healthy.
- `test_masthead.py`, the `more_panel` group, `activity_bar_click_reset` /
  `activity_bar_reset` and the client attributes read as round 1 left them. No regressions.
- The assertion-strength point on `test_history_graphs_panel` ("no card is marked") is a
  correctness finding and is in `rescope_review_2_details.md`, not repeated here.
