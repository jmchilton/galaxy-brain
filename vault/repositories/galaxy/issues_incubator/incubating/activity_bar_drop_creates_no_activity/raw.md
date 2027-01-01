# Dropping a dataset or workflow on the Activity Bar creates no activity

Found 2027-01-01 by gx_workhorse while writing E2E tests on branch `selenium_activity_bar_tests` (dev at 83f14d24a3d). Evidence is code reading plus a scripted Playwright drop that failed; nobody dragged by hand.

## What should happen

`client/src/stores/activitySetup.ts` `convertDropData` turns a dragged history dataset into a custom activity (`dataset-<id>`, opens `/datasets/<id>/preview`) and a dragged StoredWorkflow into a run shortcut (`workflow-<id>`). `ActivityBar.vue` handles `dragenter`, `dragover`, `dragleave` on the bar: `onDragEnter` converts the drag data into `dragItem`, `onDragOver` splices it into the store's activities at the hovered activity's position. Custom activities are `mutable`, and the More panel has a "Delete Activity" trash button for them (`ActivitySettings.vue`, `data-description="delete activity"`).

## What happens

`onDragOver` does:

```ts
const target = (evt.target as HTMLElement).closest(".activity-item");
if (target && dragItem.value) {
    const targetId = target.id;
    const targetIndex = activities.value.findIndex((a) => `activity-${a.id}` === targetId);
    if (targetIndex !== -1) { ... insert ... }
```

The element with class `activity-item` has no id. `ActivityItem.vue` puts `id="activity-<id>"` on the link inside it. So `targetId` is always `""`, `targetIndex` is always -1, and nothing is inserted. There is no other insert path (no `drop` handler).

History:
- release_24.2: `<b-nav-item :id="`activity-${id}`" class="activity-item">` - id and class on the same element, works.
- release_25.1 onward: `class="activity-item"` with `:link-attrs="{ id: ... }"` - id moved to the link. Broken from here by reading.
- dev since a99b4121332 (2026-12-27): `<div class="nav-item activity-item"><BLink :id=...>` - same mismatch.

The scripted check: Playwright test dragging a history dataset (`history_panel_item_component(hid)`) onto `#activity-libraries` with the framework's `drag_and_drop` (dispatches pointerdown, dragstart, dragenter, dragover, drop with a real DataTransfer); `#activity-dataset-<id>` never appeared within 20 s.

## Not covered by tests

`ActivityBar.test.js` "drag start" only checks that `dragenter` emits `dragstart` with the converted item; nothing checks insertion. No E2E test. The removed E2E test is in this record's history of the branch (see debrief) and can be restored once fixed: drop dataset on bar, activity appears with the dataset's name, survives reload, opens the preview, trash in More removes it.

## Other things noticed in the same code, unverified

- `onDragLeave` removes the dragged activity when the pointer leaves the element it entered on (`dragTarget == evt.target`), so a drag crossing child elements could drop the activity again even after a fix.
- Could not find where workflow cards set drag data for the `StoredWorkflow` branch of `convertDropData`; it may have no drag source at all.

## Fix direction

Match on the link id (`target.querySelector("[id^='activity-']")`) or put a `data-activity-id` on `.activity-item` and look that up. Add an E2E test (Playwright only: Selenium's scripted drag does not dispatch dragenter).
