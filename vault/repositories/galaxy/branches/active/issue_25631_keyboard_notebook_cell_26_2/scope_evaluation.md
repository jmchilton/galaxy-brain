Run via Opus 5.6 at high effort.

# Scope evaluation

**Recommendation: keep the scope as implemented.** Both expansions from the first round are in, and I found no other editor that traps Tab.

## Possible Decompositions

The branch adds 147 lines, over half of them test code. It could split into three PRs, in this order:

1. **Test helpers:** `a0f32e4cfcd` and `c74abef7846`. Both sibling branches also need the first.
2. **Notebook cells:** `6ea8a7fba7f` and `8e75f2c0c6b`.
3. **Custom tool editor:** `3fce1bef145`. It uses `has_focus_within` from the notebook commit, so that helper would move to the first PR.

## As implemented (recommended)

Keyboard users can leave notebook cells and are told how to leave the custom tool editor. The box around each notebook cell is no longer an empty Tab stop.

| Pros | Cons |
|---|---|
| <ul><li>Finishes the issue's notebook row</li><li>Covers both editors in `client/src` that keep Tab</li><li>Uses each editor's own keys</li></ul> | <ul><li>The custom tool editor isn't in the issue's table</li><li>The two editors are left with different keys</li></ul> |

<details>
<summary>Other places checked</summary>

Read from the source, not tried in a browser.

- **`ToolSourceDisplay.vue`** uses Monaco read-only. Its Tab commands need a writable editor, so Tab isn't kept.
- **The notebook's Text mode** is a plain text box.
- **The AI chat's mention list** takes Tab only while the list is open.

</details>

## Make both editors leave with Esc, then Tab

Add an Esc command to Monaco so both editors work the same way, instead of explaining Monaco's shortcut.

| Pros | Cons |
|---|---|
| <ul><li>One set of keys to learn</li><li>Nothing stays switched on afterwards</li></ul> | <ul><li>Esc already closes Monaco's suggestions, search and hovers</li><li>Custom key handling to maintain, on a release branch</li></ul> |

## Highlight a cell when the focus is in it

The bar beside a cell is highlighted on mouse hover only. Show it for the keyboard focus too.

| Pros | Cons |
|---|---|
| <ul><li>Same component as the removed Tab stop</li><li>Clears two ESLint warnings</li></ul> | <ul><li>`53847780406` removed exactly this, because it broke the highlighting when clicking guide options</li><li>The buttons and the code already show their own focus</li></ul> |

## Skip the line numbers

Take Ace's line numbers out of the Tab order, so each open cell has one stop instead of two.

| Pros | Cons |
|---|---|
| <ul><li>Fewer Tab presses</li></ul> | <ul><li>Keyboard users lose the fold controls beside the line numbers</li><li>Overrides Ace's own behavior</li></ul> |

## Only the notebook cells

Go back to the [original scope](alts/original_scope.md).

| Pros | Cons |
|---|---|
| <ul><li>Smallest diff, and exactly the issue's row</li></ul> | <ul><li>The custom tool editor still keeps Tab, with nothing on the page about how to leave</li></ul> |
