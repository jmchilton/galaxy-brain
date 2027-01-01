# Debrief

Recommendation: post, unassigned. Prepared 2027-01-01 against `dev` `83f14d24a3d`.

## Reproduced

With a real mouse drag in Chromium ([`drag_probe.py`](drag_probe.py)), anonymously, against the `selenium_activity_bar_tests` dev server. Its `ActivityBar.vue` and `ActivityItem.vue` match `dev`.

| Lookup | Drop on one item | Drag across several, then drop |
|---|---|---|
| Stock | nothing added | nothing added |
| Reading the link's id, patched in the browser only | added | still in the bar |

The second column's patched drag started with the shortcut already in the bar from the first.

## What changed from the raw draft

- **Broken since 25.0, not 25.1.** #19734 moved the id.
- **Datasets only.** Nothing has started a workflow drag since 24.0 (`82e142eb998` removed `WorkflowDropdown`), so the title no longer mentions workflows.
- Raw's worry that `onDragLeave` removes the item while crossing child elements did not show up in the patched drag.

## Not verified

- 25.0 to 26.2: same mismatch by reading, not run.
- Saving across a reload. The shortcut was gone after one, as expected for an anonymous session: the bar is stored only for logged-in users. Not tried logged in.
- The store write in `onDragOver` that discards activities hidden by config or permissions: code reading only.

## Left out of the proposal

- Items are inserted on hover, not on drop. By reading, dragging a dataset that already has a shortcut over the bar and out again could delete that shortcut. Check this when fixing.

## Review

One round. It confirmed the claims, added #17290 and the "Remove dropping" alternative, and added the store write. No duplicate or open fix was found.
