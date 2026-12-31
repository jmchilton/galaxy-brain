# Review debrief: expanded scope

Run via Opus 5.6 at high effort.

Acted on both bugs and one of two nits.

Fixed:
- The custom tool editor's hint was wrong once the shortcut had been used: it's a toggle that stays on, so following "press Ctrl+M, then Tab" a second time turned it back off. It now says what the shortcut switches: "Ctrl+M switches Tab between indenting and leaving the editor".
- The hint stayed on screen when the expanded documentation hid the editor. It now sits in the editor's pane and hides with it.
- The hint is localized.

Not acted on:
- `platform.system()` in the test describes the machine running it, not the browser. `paste_tool` in the same file already assumes they match.

Known limits, left as they are: with the autocomplete list open, Tab accepts the suggestion, so Esc comes first; in a scrolled file, Monaco's sticky header lines are Tab stops too.

<details>
<summary>Full review</summary>

**Verdict: fix one real bug, the hint's wording, before handoff. One smaller display problem is also worth fixing. The shortcut, the `ariaLabel`, the `tabindex` removal and the test logic all check out.** Nothing security-relevant found. I read the source and ran vitest for `components/Markdown/Editor` and `components/Tool` (41 files, 222 tests, all pass). I did not run the new browser test or use a real browser.

## Real bugs

**1. `client/src/components/Tool/CustomToolEditor.vue:60`: the hint is wrong once Tab mode is on.**
- **Cause:** the shortcut is a toggle. `toggleTabFocusMode.js` flips a page-wide `TabFocus` value (`editor/browser/config/tabFocus.js`), and nothing resets it on blur or unmount. New editors read the current value (`codeEditorWidget.js:1528`).
- **Scenario:** press Ctrl+M, then Tab to leave. Come back later, even after visiting another Galaxy page without a reload. The hint still says "Press Ctrl+M, then Tab to leave the editor". Following it turns the mode off, so Tab indents and the user is stuck until they press it again.
- **Also:** nothing visible explains why Tab no longer indents on return. The `ariaLabel` repeats the same instruction. Monaco does announce each toggle to screen readers, but sighted keyboard users get nothing.
- **Fix:** word it so it is true in both states, with no state tracking:
```ts
const keysHint = `${isMac ? "Ctrl+Shift+M" : "Ctrl+M"} switches Tab between indenting and leaving the editor`;
```
Update the expected text in `test_custom_tools.py:57` to match.

**2. `CustomToolEditor.vue:321`: the hint stays when the editor is hidden (low severity).**
- With documentation expanded, `CustomToolEditorWorkspace.vue` hides the editor pane with `v-show`. The hint sits outside the workspace, so it still shows under the documentation.
- In the stacked layout for narrow screens (768px and below), it sits below the documentation instead of the editor.
- **Fix:** move it into the `editor` slot, so it hides with the pane. The slot then needs its own column, because the Monaco wrapper is `height: 100%`:
```vue
<div class="d-flex flex-column h-100">
    <div class="flex-grow-1" style="min-height: 0"><VueMonacoEditor ... /></div>
    <small ...>{{ keysHint }}</small>
</div>
```
I haven't checked this layout in a browser.

## Cheap nits
- **Localisation:** the string is plain, while the `CellCode.vue` hint on this branch uses `localize()`. The rest of this file isn't localised, but `localize()` with a template string has precedent (`FormRepeat.vue:36`).
- **Test platform check (`test_custom_tools.py:47`):** `platform.system()` describes the test runner, while the page uses the browser's user agent. They differ only with a remote browser, e.g. a Mac driving Selenium in Linux Docker. `paste_tool` already makes the same assumption, so leaving it is fine.

## Checked and fine
- **Shortcut:** Monaco 0.52.2 binds Ctrl+M, and Ctrl+Shift+M on a Mac (the real Ctrl key, not Cmd). Nothing else in Monaco binds M. I found no override in the Vue wrapper, and none of Galaxy's key handlers I found use it.
- **`isMac`:** Galaxy looks for "MAC" in the user agent; Monaco looks for "Macintosh", or iPad/iPhone with touch. They agree on ordinary desktop and iOS browsers. Destructuring it from the store loses reactivity, but the value never changes.
- **`ariaLabel`:** it goes straight onto Monaco's textarea. Monaco replaces it only if accessibility support is explicitly turned off, which Galaxy doesn't do.
- **Options object:** it was already rebuilt on each render before this change, so there is no new cost while typing.
- **Layout:** the workspace is `flex: 1; min-height: 0`, so the hint takes one line and the editor shrinks to fit, with no overflow.
- **Test logic:**
  - The starter tool is 17 lines, so the centre of `.view-lines` is in view in the default 1280x1000 window.
  - Monaco's textarea is inside `.monaco-editor`, so `has_focus_within` works.
  - The first Tab assertion proves the trap exists and the last proves the exit, so the test isn't vacuous.
  - Both drivers hold the modifiers correctly.
- **`has_focus_within`:** a sensible shared helper, and the `test_pages.py` conversion is equivalent.
- **Removed `tabindex`:** no focus handler, style, selector or test in the Markdown editor or Selenium code depended on it. The cell's buttons are still reachable.

## Known limits, no change suggested
- With the autocomplete list open, Tab accepts the suggestion even in Tab mode; Esc closes the list first.
- In a scrolled file, Monaco's sticky header lines are Tab stops of their own, so leaving can take more than one Tab.

</details>
