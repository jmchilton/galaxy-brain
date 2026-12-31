Run via Opus 5.6 at high effort.

# Scope evaluation

**Recommendation: expand modestly.** Show how to leave the custom tool editor, which keeps Tab the same way, and remove the unnamed Tab stop around each notebook cell.

## Possible Decompositions

The branch adds 106 lines, over half of them test code. It could split into two PRs, in this order:

1. **Test helper:** `tab_to` moves to the shared Selenium mixin (`a0f32e4cfcd`). Both sibling branches need it too.
2. **Notebook cell:** the Ace option, the hint, the selectors and the browser test (`a2ef26a034c`).

If the scope grows, the custom tool editor could be a third PR. It shares no code with the notebook cell.

## As implemented

Tab, Enter and Escape work in notebook cells, and a hint under the cell shows the keys. This covers the issue's whole notebook row.

| Pros | Cons |
|---|---|
| <ul><li>Finishes the row</li><li>Small, and uses Ace's own option</li></ul> | <ul><li>The custom tool editor still keeps Tab, with nothing on the page about how to leave</li><li>Each cell still has a Tab stop with no name or action</li></ul> |

## Add the custom tool editor (recommended)

Add a line under the editor in `CustomToolEditor.vue`: press Ctrl+M (Ctrl+Shift+M on a Mac), then Tab to leave. `eventStore.isMac` already tells the two apart. Add a keyboard test to `test_custom_tools.py`.

| Pros | Cons |
|---|---|
| <ul><li>Fixes the only other code editor in `client/src` that keeps Tab</li><li>Only a line of text: Monaco already has the shortcut</li><li>The file is on `release_26.2`</li></ul> | <ul><li>Not in the issue, so its table needs a new row</li><li>Only users allowed to create custom tools see this page</li><li>#25464 (open, for `dev`) also changes `test_custom_tools.py`</li></ul> |

<details>
<summary>What Monaco does by default</summary>

Read from the source of the installed version. Not tried in a browser.

- **Tab and Shift+Tab** indent and outdent while the editor is writable. Escape doesn't leave.
- **Ctrl+M**, or Ctrl+Shift+M on a Mac, makes Tab move the focus instead. Monaco announces the change to screen readers. It applies to every Monaco editor on the page until pressed again.
- **Nothing advertises it.** The editor's default label doesn't mention the shortcut, and neither does Galaxy's page. WCAG 2.1.2 allows a non-standard way out only if the user is told about it, so a hint is enough.
- **The `tabFocusMode` option doesn't help.** It exists, but the Tab commands check the shortcut's own setting instead.
- **`ToolSourceDisplay.vue`** also uses Monaco, but read-only. The Tab commands need a writable editor, so it shouldn't trap the focus.

`CellCode.vue` is the only Ace editor. The notebook's **Text** mode is a plain text box.

</details>

## Remove the empty Tab stop around each cell (recommended)

`CellWrapper.vue` has `tabindex="0"` with `role="presentation"`, so Tab stops on every cell's outer box, which has no name and does nothing. Remove the `tabindex`.

| Pros | Cons |
|---|---|
| <ul><li>One attribute, on the path to the code this branch fixes</li><li>One less Tab press per cell</li><li>ESLint reports the same warnings without it</li></ul> | <ul><li>Small conflict with `fix_markdown_cell_menu_focus`, which edits the same tag</li></ul> |

<details>
<summary>Where it came from</summary>

`ac3a5f32a8e` added it together with focus handlers for the hover highlight. `53847780406` removed the handlers, and the `tabindex` stayed.

</details>

## Skip the line numbers

Take Ace's line numbers out of the Tab order, so each open cell has one stop instead of two.

| Pros | Cons |
|---|---|
| <ul><li>Fewer Tab presses</li></ul> | <ul><li>Keyboard users lose the fold controls beside the line numbers</li><li>Overrides Ace's own behavior</li></ul> |

## Only the Ace option

Drop the visible hint and the darker focus ring.

| Pros | Cons |
|---|---|
| <ul><li>Smallest fix</li></ul> | <ul><li>Sighted keyboard users aren't told about Enter and Escape</li><li>The issue asks for the hint</li></ul> |
