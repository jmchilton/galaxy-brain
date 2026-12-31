Run via Opus 5.6 at high effort.

# Polish E2E tests debrief

Made the keyboard test wait for the hint's text instead of reading it once, and moved its last hard-coded selector to `navigation.yml`.

The edited test has not been run in a browser since these changes.

## Changed

- **Hint text:** `wait_for_text()` waits for the element to be visible, then reads the text once. The hint is always visible, so that was no wait at all, and a slow re-render could fail it. A new helper, `_wait_for_cell_code_keys_hint`, polls with `_wait_on` for up to 5 seconds. All five hint checks use it.
- **Selector:** `_cell_code_has_focus` had the `data-description` written into its script. It now uses `markdown_cell_editor.code`.

## Checked, no change needed

- **Focus checks after a key press:** Ace and the browser move the focus while handling the key, so these don't need a wait.
- **Sleeps:** none.
- **Screenshots:** `pages_cell_code_focused` and `pages_cell_code_editing` cover both hints.
- **DOM decoration:** the code, the hint and the editor switch have a `data-description`. The code's tab stop is found by Ace's own label, which is also what screen readers use.
- **`navigation.yml`:** `editor_mode_button` still matches `fix_markdown_cell_menu_focus`.
- **Client refactoring:** none, since this is a release branch.
