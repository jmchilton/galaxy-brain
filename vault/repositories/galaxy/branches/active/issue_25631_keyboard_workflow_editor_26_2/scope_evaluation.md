Run via Opus 5.6 at high effort.

# Scope evaluation

**Recommendation: one very small expansion. Keep the focus when the settings are maximized or minimized (scope 2).** It is the same bug this branch fixes for opening, closing and disconnecting, in a file it already edits. Both workflow editor rows of the issue are done, so the branch is also complete as it is.

## Possible Decompositions

The branch adds 234 lines, a little under half of them client code. Its commits could become these PRs, in this order:

1. **Test helpers:** `a0f32e4cfcd` and `e3d5333cfd1`. No client changes. The first commit is shared with the notebook branch.
2. **Connection menu:** `06c5fed2396`, `7640381c864`, and from `8c9ae6843f1` the Escape key and the names of unlabelled steps.
3. **Step button and focus:** `db0ff9cb76c` and the rest of `8c9ae6843f1`, including the disconnect button, which hands the focus to the step's button.

2 and 3 only share the new browser test, which would have to be split between them.

## 1. As implemented

Each step has a button that opens its settings and moves the focus there; closing them or disconnecting an input returns it to the button. The connection menu ignores the key press that opened it, accepts Space, closes with Escape, and isn't offered in read-only graphs.

| Pros | Cons |
|---|---|
| <ul><li>Covers both workflow editor rows of the issue</li><li>A keyboard user can open, edit and close a step without losing their place</li><li>Reviewed</li></ul> | <ul><li>Maximizing or minimizing the settings still loses the focus</li></ul> |

## 2. Also keep the focus on maximize and minimize (recommended)

The two buttons replace each other, so pressing one removes it and the focus with it. Make them one button whose title and icon change.

| Pros | Cons |
|---|---|
| <ul><li>Confirmed in a component test: the focus falls to the page body both ways</li><li>One button in place of two, so the code shouldn't grow</li><li>The titles stay the same</li></ul> | <ul><li>Older than this branch, and not in the issue</li><li>#25498 edits the same two buttons, so it adds a small conflict</li><li>Needs another short review, and a few lines in the browser test</li></ul> |

## 3. Scope 2 plus removing a step

Using a step's Remove button by keyboard also loses the focus, because the whole step goes away.

| Pros | Cons |
|---|---|
| <ul><li>The last control on a step that loses the focus</li></ul> | <ul><li>No obvious place for the focus to go: the next step, the previous one or the canvas</li><li>Undo and removing several steps at once raise the same question</li></ul> |

## 4. Move the focus in invocation graphs too

Selecting a step there shows its card below the graph, and the focus stays on the step.

| Pros | Cons |
|---|---|
| <ul><li>The same long way to Tab as the editor had</li></ul> | <ul><li>Other components, and the card has no close button to return from</li><li>The issue is about the editor</li></ul> |

## 5. Return the focus only after keyboard use

Closing the settings or disconnecting with the mouse also moves the focus to the step, so the next Enter or Space opens it. The re-scope's review left this open.

| Pros | Cons |
|---|---|
| <ul><li>Mouse users see no change at all</li></ul> | <ul><li>Some screen readers send clicks that look like a mouse's, and would lose the focus again</li><li>Returning the focus after closing is normal practice, and no ring shows</li></ul> |

## 6. Select several steps with the keyboard

Shift+Enter on a step's button could do what Shift+click does.

| Pros | Cons |
|---|---|
| <ul><li>Small: `toggleSelected` exists</li></ul> | <ul><li>A new feature that nobody has asked for</li><li>Needs a way to find the shortcut and to announce the selection</li></ul> |

## 7. Everything else on the canvas that needs a mouse

Moving steps, and adding and editing comments.

| Pros | Cons |
|---|---|
| <ul><li>Would make the whole canvas usable by keyboard</li></ul> | <ul><li>New features with their own design questions</li><li>Overlaps #25498's changes to dragging</li></ul> |

## 8. Clearer names for a step's other buttons

"clone node", "destroy node" and the output buttons don't say which step or output they belong to.

| Pros | Cons |
|---|---|
| <ul><li>Small, and in files the branch edits</li></ul> | <ul><li>A screen reader problem; the keyboard already works</li><li>Best done for all the buttons together</li></ul> |

## 9. Back to the original scope

Drop `8c9ae6843f1`, which leaves the [alt branch](alts/original_scope.md).

| Pros | Cons |
|---|---|
| <ul><li>About 100 lines fewer</li><li>Less to reconcile with #25498</li></ul> | <ul><li>After opening a step, a keyboard user has to Tab past every later step to reach its settings</li><li>Closing the settings loses the focus</li></ul> |

## Coordination with #25498

It is open against `dev` and edits all five components this branch changes. Whichever merges second has to keep the keydown handling, the Escape key and the focus moves. The unlabelled steps' names are fixed the same way in both.
