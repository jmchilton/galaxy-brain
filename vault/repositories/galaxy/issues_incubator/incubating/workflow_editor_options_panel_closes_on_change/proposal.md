# The workflow editor's Options panel closes whenever the workflow changes

Since 26.1, adding, undoing or saving a change in the workflow editor while the Options panel is open replaces it with the Attributes panel.

```text
Options is open, then you draw a comment on the canvas:

        Before                 Expected                 Actual
 ┌──────────────────┐    ┌──────────────────┐    ┌──────────────────┐
 │ Workflow Options │    │ Workflow Options │    │ Attributes       │
 │  Search options  │ ─► │  Search options  │    │  Name            │
 │  Workflows     ★ │    │  Workflows     ★ │    │  Version         │
 │  Report        ★ │    │  Report        ★ │    │  Short Descr...  │
 └──────────────────┘    └──────────────────┘    └──────────────────┘
```

To reproduce on `dev`:

1. Open a workflow in the editor and click Options in the Activity Bar.
2. Pick the text comment tool in the canvas toolbar and drag on the canvas to place a comment.
3. The side panel switches to Attributes.

Undo and save do the same. Reopening Options only helps until the next change.

<details><summary>Cause</summary>

The Changes badge and the Save tooltip are part of the editor's [list of default activities](https://github.com/galaxyproject/galaxy/blob/83f14d24a3de7d418e647d81f9c5b3b48e051bc5/client/src/components/Workflow/Editor/modules/activities.ts), so each change to the workflow produces a new list. `ActivityBar.vue` passes it to the activity store, which runs [`sync()`](https://github.com/galaxyproject/galaxy/blob/83f14d24a3de7d418e647d81f9c5b3b48e051bc5/client/src/stores/activityStore.ts). That ends by replacing any open panel it does not recognize with the first panel in the bar, which is Attributes unless the user has reordered it:

```ts
const allSideBarsSet = new Set([...allSideBars, ...specialPanelActivityIds.value]);
const firstSideBar = allSideBars[0];

if (firstSideBar && !allSideBarsSet.has(toggledSideBar.value)) {
    toggledSideBar.value = firstSideBar;
}
```

Options has the id `settings`. It is built into `ActivityBar.vue` rather than listed as an activity, so it is never recognized.

</details>

## Context

- Introduced by 🔀 #22141, which added the Changes badge. It fixed the same problem for the Best Practices panel, but not for Options.

## Proposed Approach

Have `ActivityBar.vue` tell the store about its own built-in panels along with the special activities it already registers, and add a test that Options stays open when the default activities change.

<details><summary>Details</summary>

- #22141 added `setSpecialPanelActivityIds` for Best Practices. Registering `settings` through it in a running editor kept Options open when adding a comment, saving and undoing.
- Each call replaces the whole list, so the built-in and special ids must be passed together.
- `notifications` and `admin` are built in and unregistered too. Register them only while their buttons are available, so a saved panel the user can no longer open is still replaced. From reading the code, Notifications has the same problem in the editor when the notification system is enabled.

</details>

## Alternative Approaches

The editor could stop re-syncing when only a badge or tooltip changed, or `sync()` could stop replacing panels it does not recognize. We prefer registering the built-in panels because it is small, extends the existing fix, and covers every cause of a sync.

<details><summary>Alternatives In Detail</summary>

### Alternative: Keep badges and tooltips out of the default activities

Syncing the whole bar to update a badge is more work than needed, and avoiding it may be worthwhile on its own. But Options would still close on any other sync, such as when the user's access to custom tools loads.

### Alternative: Stop replacing unrecognized panels

The replacement is there for a saved panel that no longer exists, which would otherwise leave an empty side panel. The store's tests cover it.

</details>
