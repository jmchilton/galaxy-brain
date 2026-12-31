# Re-scope debrief

Expanded, as the [scope evaluation](earlier_drafts/1/scope_evaluation.md) recommended. The original is kept as an [alt branch](alts/original_scope.md).

- **Custom tool editor:** it keeps Tab for indenting too. Monaco has a shortcut that makes Tab move the focus (Ctrl+M, or Ctrl+Shift+M on a Mac), but nothing on the page said so. It's now shown under the editor and included in the editor's label for screen readers. New browser test: `test_editor_can_be_left_with_keyboard`.
- **Notebook cells:** the box around each cell was a Tab stop with no name or action, left over from removed focus handlers. It no longer is one.
- `has_focus_within` is a new shared Selenium helper, used by both browser tests.

Each addition is its own commit, so either can be dropped. The custom tool editor isn't in the table of #25631, which this branch didn't edit.
