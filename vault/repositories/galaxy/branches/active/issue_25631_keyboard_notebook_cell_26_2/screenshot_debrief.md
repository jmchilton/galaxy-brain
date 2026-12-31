Screenshots successfully obtained.

The notebook ones are from Selenium, because the Playwright ones predate the current hint text. The custom tool ones are from Playwright. The files are in `screenshots/`, which isn't committed.

| File | Shows |
| --- | --- |
| `pages_cell_code_focused.png` | A cell's code focused with Tab: a ring around the code and "Press Enter to edit" below it |
| `pages_cell_code_editing.png` | The same cell while editing: a cursor, no ring, and "Press Esc, then Tab to leave" |
| `custom_tool_editor_keys_hint.png` | The line about Ctrl+Shift+M under the custom tool editor |
| `custom_tool_documentation_split.png` | The same line with the documentation open beside the editor. It fits on one line at 1600px |

- The cell's ring is 2px and dark blue. It surrounds the code, not the line number or the whole cell.
- On Selenium the custom tool editor's text is shifted up and to the left in `custom_tool_editor_keys_hint`. That comes from the driver's scrolling and also happens without the branch, so the Playwright shot is used.
- The shots are from a Mac, so they show Ctrl+Shift+M. The Ctrl+M text for other systems isn't captured.
