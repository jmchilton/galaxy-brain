Run via Opus 5.6 at high effort.

# Baseline refactor

The move of `tab_to` into the shared Selenium mixin is now its own commit, before the fix.

| Commit | Contents |
|---|---|
| `a0f32e4cfcd` Move tab_to into the shared Selenium mixin | `framework.py`, `test_workflow_editor.py` |
| `a2ef26a034c` Let keyboard users leave a notebook cell's code | `CellCode.vue`, `MarkdownEditor.vue`, `navigation.yml`, `test_pages.py` |

- **Why split a branch this small:** the move stands on its own and has a caller on the base, `test_aria_connections_menu`. The fix commit is then only about notebook cells.
- **Behavior on the base:** the existing callers find the same controls. The helper can now also match a control's visible text or an exact name.
- **No code changed:** the final tree is identical to the previous single commit, `09c1e60baaf`.
- **Sibling branches:** they carry the same `tab_to` inside other commits. Trial merges show no conflict over it.

The rest is the fix itself. The new `data-description` attributes and selectors have no use without its test, so they stay with it.
