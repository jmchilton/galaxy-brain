# The workflow editor's Options panel closes whenever the workflow changes

Found 2027-01-01 by gx_workhorse on branch `selenium_activity_bar_tests` (dev at 83f14d24a3d). Confirmed with a throwaway Selenium (Chrome 159) test, not by hand.

## Reproduce

1. Open a workflow in the editor.
2. Click Options (the editor's More button, `#activity-settings`). The "Workflow Options" panel opens.
3. Change the workflow without using the side panel, e.g. pick the text comment tool in the canvas toolbar and drag on the canvas to place a comment.
4. The side panel switches to Attributes. Expected: Options stays open.

The probe: after opening Options and selecting the comment tool the panel was still visible; right after the comment appeared on the canvas the panel (`.activity-settings-panel`, a class added on the branch) was gone. The same thing made an E2E test flaky: the panel closed shortly after a save of a new workflow landed, and once again between hiding an activity and clicking Reset.

## Cause (by reading)

`client/src/components/Workflow/Editor/modules/activities.ts` `useWorkflowActivities` returns a computed list that depends on `undoStackLength` (the Changes indicator), `hasChanges` (the Save tooltip), `canUseUnprivilegedTools` and `isNewTempWorkflow`. `Index.vue` passes it as `:default-activities`. `ActivityBar.vue` watches that prop and calls `activityStore.overrideDefaultActivities(defaults)`, which calls `sync()`.

`sync()` in `client/src/stores/activityStore.ts` ends with:

```ts
if (isSideBarOpen.value) {
    const allSideBars = activities.value.flatMap((a) => (a.panel ? [a.id] : []));
    const allSideBarsSet = new Set([...allSideBars, ...specialPanelActivityIds.value]);
    const firstSideBar = allSideBars[0];
    if (firstSideBar && !allSideBarsSet.has(toggledSideBar.value)) {
        toggledSideBar.value = firstSideBar;
    }
}
```

`"settings"` (the More/Options panel) is neither an activity with a panel nor a special panel id, so every sync while it is open replaces it with the first panel. In the analysis view sync only runs when the user changes, so it is rarely seen there (it can undo a click on More that lands while the user's own bar is still loading - the E2E helpers retry for that). In the editor it runs on every undo stack change. `"notifications"` and `"admin"` are in the same position in the analysis view.

## Fix direction

Treat the bar's own built-in panels (`settings`, `notifications`, `admin`) as known side bars in `sync()`, or stop the editor from re-running `overrideDefaultActivities` when only an indicator or tooltip changed.

## Tests

No coverage. `test_workflow_editor_bar_is_separate` on the branch re-opens Options before its second click because of this; once fixed that call (and its comment) can go, and a test can assert Options stays open across a canvas change. The probe is kept at `~/.gxt/sabt/probe_tests.py` on the host only while the branch is being worked on; it is 15 lines and described above.
