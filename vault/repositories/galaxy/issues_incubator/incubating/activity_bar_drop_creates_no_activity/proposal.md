# Dropping a dataset on the Activity Bar no longer adds an activity

Dragging a dataset from the history onto the Activity Bar should add a shortcut that opens it, but since 25.0 the drop does nothing.

```text
Drag "1: drag me" from the history onto Workflows, and drop it:

   Expected          Actual
 ┌───────────┐    ┌───────────┐
 │  Upload   │    │  Upload   │
 │  Tools    │    │  Tools    │
 │  drag me  │ ◄─ │  Workflows│   nothing added,
 │  Workflows│    │  ...      │   no error
 │  ...      │    │           │
 └───────────┘    └───────────┘
```

To reproduce on `dev`:

1. Upload any dataset.
2. Drag it from the history panel onto an item in the Activity Bar.
3. Drop it. The bar is unchanged, and no message explains why.

Dropping is the only way to add a dataset to the bar, so the feature is currently unreachable.

<details><summary>Cause</summary>

[`onDragOver`](https://github.com/galaxyproject/galaxy/blob/83f14d24a3de7d418e647d81f9c5b3b48e051bc5/client/src/components/ActivityBar/ActivityBar.vue#L223) finds the hovered activity by the `id` of the closest `.activity-item`:

```ts
const target = (evt.target as HTMLElement).closest(".activity-item");
...
const targetId = target.id;
const targetIndex = activities.value.findIndex((a) => `activity-${a.id}` === targetId);
```

`.activity-item` has no `id`. The `activity-<id>` is on the link inside it, so `targetId` is always empty, no activity matches, and nothing is inserted:

```html
<div class="nav-item activity-item">
    <a id="activity-workflows" class="nav-link">
```

The existing unit test checks that dragging a workflow into the bar converts it to an activity, but not that the activity is inserted.

</details>

## Context

- Dropping items on the bar was added in 🔀 #16196.
- Broken by 🔀 #19734, which moved the `id` from the item to its link to fix a tour target.
- 🎯 #17290 proposes pinboards, which could replace this feature. It is still open.

## Proposed Approach

Look up the hovered activity by something that is on `.activity-item`, such as a new `data-activity-id` attribute, and add a test that drops a dataset and checks that the activity appears.

<details><summary>Details</summary>

- Changing only the lookup makes the drop work: with `onDragOver` reading the link's `id` instead, the same drag added the dataset. It also stayed in the bar when dragged across several items before dropping.
- The insert should also go through the `activities` setter, as reordering does. `onDragOver` saves the filtered list straight to the store, so a working drop would discard activities the server config or user's permissions hide, such as Interactive Tools. The next page load adds them back, but forgets whether the user had hidden them.
- `onDragOver` also accepts workflows, but nothing in the client has started a workflow drag since 24.0, when the old workflow menu that did was removed. Making workflow cards draggable, or removing that branch, is a separate change.

</details>

## Alternative Approaches

The `id` could move back to `.activity-item`, the handler could read the `id` of the link inside it, or dropping could be removed in favor of pinboards (#17290). We prefer a separate attribute because tours and tests also rely on the `id`, and moving it for a tour is what broke dropping.

<details><summary>Alternatives In Detail</summary>

### Alternative: Move the id back to the item

This restores the old markup, but undoes the tour fix in #19734 and changes what every `#activity-...` selector clicks on.

### Alternative: Read the id of the link inside the item

This is the smallest change, and a reasonable choice for a backport. The handler would still depend on the markup inside `ActivityItem`, so another change there could break it again without an error.

### Alternative: Remove dropping

This would delete code that has not worked since 25.0, and #17290 already asks whether pinboards could replace it. But pinboards do not exist yet, and the fix is small.

</details>
