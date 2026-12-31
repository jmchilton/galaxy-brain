Run via Opus 5.6 at high effort.

# Polish E2E tests debrief

No changes were needed: both keyboard tests already use `navigation.yml`, shared helpers and waits.

## Checked

- **Selectors:** none are written into the new tests. The custom tool editor's hint has its own `data-description`.
- **Shared helpers:** `tab_to`, `has_focus_within` and `platform_modifier_key` are each used more than once. `_wait_for_cell_code_keys_hint` is used five times in one test, so it stays in `test_pages.py`.
- **Waits:** no sleeps were added. The notebook hint's text changes with the focus, so the test polls for it. The custom tool editor's hint never changes, so waiting for it to be visible is enough.
- **Focus checks after a key press:** the browser moves the focus while handling the key, so they need no wait.
- **Screenshots:** `pages_cell_code_focused`, `pages_cell_code_editing` and `custom_tool_editor_keys_hint`.
- **Sleeps and raw selectors in `open_tool_editor` and `paste_tool`:** they were there before this branch, so they were left alone.
- **Client refactoring:** none for the tests, since this is a release branch.
