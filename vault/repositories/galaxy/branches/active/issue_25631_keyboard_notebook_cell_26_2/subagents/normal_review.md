# Review debrief

Run via Opus 5.6 at high effort.

Acted on every finding but two nits.

Fixed:
- Put `@retry_assertion_during_transitions` back on `assert_workflow_has_changes_and_save`; moving `tab_to` had taken it. All three branches had the slip.
- The hint now says only what applies: "Press Enter to edit" on the code, "Press Esc, then Tab to leave" while editing, nothing on the line numbers. The browser test checks both texts.
- The hint is localized, and the focus ring is darker.

Not acted on:
- Naming Tab in Ace's own labels: Ace sets them, and they already say Enter and Escape.
- `exact` is unused in `tab_to` here: kept, so the helper is the same on all three branches.

Possible follow-up: `CustomToolEditor.vue` (Monaco) may trap Tab the same way. Not checked in a browser.

<details>
<summary>Full review</summary>

**Verdict: fix one real bug in the test framework, and make the hint match its state. The Ace option itself is right and does fix the keyboard trap.** Nothing security-relevant found. This was a source read only; I ran no browser or tests.

## Real bugs

**1. `lib/galaxy_test/selenium/framework.py:691`: `tab_to` took the decorator from `assert_workflow_has_changes_and_save`.**
- `tab_to` was inserted between `@retry_assertion_during_transitions` and the method it decorated. On `origin/release_26.2` (line 689) the decorator belongs to `assert_workflow_has_changes_and_save`.
- That helper now runs once, with no retry. It checks `assert not save_button.has_class("g-disabled")`, which can race the button becoming enabled. More than 30 calls in `test_workflow_editor.py` could become flaky.
- `tab_to` now retries, which it didn't before. A transition error or `AssertionError` partway through restarts it from wherever focus has got to.
- Fix: put `tab_to` above the decorator.
```python
        return GALAXY_TEST_SELENIUM_ADMIN_USER_EMAIL

    def tab_to(self, ...):
        ...

    @retry_assertion_during_transitions
    def assert_workflow_has_changes_and_save(self):
```
- **The same mistake is in both sibling worktrees:** `issue_25631_keyboard_wizard_cards` (`framework.py:687`) and `issue_25631_keyboard_workflow_editor_26_2` (`framework.py:691`). Fix all three.

**2. `CellCode.vue:5-7, 131`: the hint is wrong in some states (low severity, but it is the user-facing half of the fix).** It shows for any focus inside the cell, and there are three such states:

| Focus on | What the keys do | Hint |
|---|---|---|
| Gutter (first stop going forward) | Enter only reaches fold/annotation controls, and does nothing if there are none. Tab moves on to the code. | "Enter to edit" is wrong |
| Code area (`ace_scroller`) | Enter edits. Tab leaves without Esc. | Esc is not needed |
| Editing (textarea, including after a mouse click) | Enter adds a new line. Esc then Tab leaves. | "Enter to edit" is wrong |

- The gutter case matters most: a keyboard user's first stop says "Enter to edit", and Enter doesn't edit.
- Suggested fix: choose the text by state. The existing Ace `focus`/`blur` handlers fire only for the textarea, so they can set an `editing` ref: "Press Esc, then Tab to leave" when editing, otherwise "Press Enter to edit". Hide the hint while the gutter has focus, e.g. show it only for `.cell-code:has(.ace_scroller:focus, .ace_text-input:focus)`.
- The test only checks that the hint is visible, so it wouldn't catch this. If you split the text, assert it before and after Enter.

## Cheap nits
- **Localisation:** the hint is a plain string. Add `v-localize`. Neighbours are mixed: `ConfigureGalaxy.vue` and `MarkdownToolBox.vue` use it, `CellWrapper.vue` titles don't.
- **Focus ring:** Ace's ring on the code area and gutter is `#5E9ED6`, about 2.9:1 on white, just under the 3:1 guideline for non-text. A darker `box-shadow` colour on `.cell-code .ace_keyboard-focus:focus` would fix it.
- **Screen readers:** the template comment is only partly true. The code area's label says Enter and Escape, but the textarea's label is just "Cursor at row N", and neither mentions Tab after Escape. Ace's `textInputAriaLabel` option could add it for anyone who clicks straight in.
- **`exact` in `tab_to`:** unused on this branch; only `wizard_cards` uses it. Fine if the helper is deliberately identical across the three branches, otherwise drop it here.

## Checked and fine (Ace 1.44.0 source)
- **Leaving the cell:** the textarea gets `tabindex=-1`, and Esc moves focus to the code area, where Tab isn't intercepted. Fold widgets and scrollbars are not extra tab stops. With multiple cursors, the first Esc only collapses them, which is normal.
- **Cost:** each open cell now has two tab stops (gutter and code).
- **Mouse users:** a click still ends in the textarea. Clicking the gutter of an unfocused editor may move focus briefly before Ace restores it. They also see the hint, and Esc now stops editing.
- **CellCode focus/blur handlers:** still correct. On the code area the grey background goes and Ace's ring replaces it.
- **Autocompletion and read-only:** neither is used by `CellCode`.
- **Unmount:** the Ace editor was never destroyed on unmount before this branch either. The option adds no document-level listeners.
- **Layout:** each open cell is permanently one small line taller, so nothing shifts on focus. The cell-type label at bottom right now sits on that line instead of over the code.
- **Hint contrast:** about 8.9:1, fine.
- **Test:** not vacuous. Without the option, `tab_to("Editor content")` fails. If Enter didn't start editing, the following Tab would leave the cell and fail the focus assert. The unsaved indicator is driven by a content comparison, so it shows a real edit. The Esc, forward and backward exits are each asserted.
- **`tab_to` move:** the workflow editor callers pass a long aria-label phrase, so the added text match shouldn't affect them. "Edit Cell" is found through the button's tooltip text, which is always in the DOM.

## Other editors
`CellCode.vue` is the only Ace user in `client/src`. `components/Tool/CustomToolEditor.vue` uses an editable Monaco editor with no Tab setting or hint, so it probably has a similar trap. Monaco normally has a Ctrl+M toggle for this, but nothing on the page says so. It is out of scope here but worth noting on #25631. `ToolSourceDisplay.vue` is read-only Monaco; I didn't check its Tab behaviour.

## Not verified
Actual browser behaviour (Selenium or Playwright), Safari/Firefox focus differences, real screen reader output, and how the hint line looks. There is no vitest for `CellCode`, and I don't suggest adding one, since the browser test covers the behaviour.

</details>
