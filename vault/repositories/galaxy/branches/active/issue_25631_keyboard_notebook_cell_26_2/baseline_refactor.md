Run via Opus 5.6 at high effort.

# Baseline refactor

Two test refactorings now come before the fixes. The second is new in this round, split out of the custom tool editor commit.

| Commit | Contents |
|---|---|
| `a0f32e4cfcd` Move tab_to into the shared Selenium mixin | Refactoring, unchanged and shared with `issue_25631_keyboard_workflow_editor_26_2` |
| `c74abef7846` Ask the browser for the custom tool tests' select all key | Refactoring, new commit |
| `6ea8a7fba7f` Let keyboard users leave a notebook cell's code | Fix |
| `3fce1bef145` Tell keyboard users how to leave the custom tool editor | Fix |
| `8e75f2c0c6b` Remove the empty Tab stop around each notebook cell | Fix |

- **`c74abef7846`:** `paste_tool` picked its key from the machine running the tests. It now uses the existing `platform_modifier_key()`. The callers are tests already on the base, so it doesn't depend on the fixes.
- **What moved:** only that change. The files are the same as before the split.
- **Left in the fixes:**
  - `has_focus_within` has no caller on the base.
  - The flex column in `CustomToolEditorWorkspace.vue` is only there to make room for the hint.
