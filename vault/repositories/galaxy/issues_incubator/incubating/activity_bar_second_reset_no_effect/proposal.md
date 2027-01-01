# Resetting the Activity Bar a second time does not bring back hidden items

Reset in the Activity Bar's More panel brings hidden items back the first time, but if you hide one again, the next Reset leaves it hidden.

| Step | Libraries should be | Libraries is |
|---|---|---|
| Hide Libraries | hidden | hidden |
| **Reset** | shown | shown ✅ |
| Hide Libraries again | hidden | hidden |
| **Reset** | shown | **hidden** ❌ |

To reproduce on `dev`:

1. Log in and open More in the Activity Bar.
2. Click the star next to Libraries to hide it, then click Reset and confirm. Libraries comes back.
3. Hide Libraries again, then click Reset and confirm. Libraries stays hidden, although the dialog just offered to restore the defaults.

Reloading the page does not bring Libraries back by itself, but one more Reset after the reload does.

The Options panel in the workflow editor has the same Reset and the same problem, for example with Download.

<details><summary>Cause</summary>

[`restore()`](https://github.com/galaxyproject/galaxy/blob/83f14d24a3de7d418e647d81f9c5b3b48e051bc5/client/src/stores/activityStore.ts#L65) copies the array of default activities, but not the activities in it:

```ts
function restore() {
    activities.value = currentDefaultActivities.value.slice();
}
```

After a Reset, the user's activities and the defaults are therefore the same objects. Hiding one sets `visible` on [the object itself](https://github.com/galaxyproject/galaxy/blob/83f14d24a3de7d418e647d81f9c5b3b48e051bc5/client/src/components/ActivityBar/ActivitySettings.vue#L63), which changes the default too, and the next Reset restores the changed default.

The first Reset works because `sync()`, which fills the bar on page load, copies each activity. Reloading the page recreates the defaults, so Reset works once more. In the workflow editor, the defaults are also recreated when the workflow goes from saved to unsaved or its undo history grows, so edit nothing between the steps when reproducing it there.

</details>

## Context

- Reset was added in 🔀 #18469 and first released in 24.2.

## Proposed Approach

Copy each activity in `restore()`, as `sync()` already does, and add a store test that hides, resets, hides and resets again.

<details><summary>Details</summary>

```ts
activities.value = currentDefaultActivities.value.map((a) => ({ ...a }));
```

With this change, the steps above bring the item back both times, in the main Activity Bar and in the workflow editor.

</details>

## Alternative Approaches

Hiding could replace the activity instead of changing it, or the defaults could be made read-only. We prefer copying in `restore()` because it is one line and covers everything that changes an activity.

<details><summary>Alternatives In Detail</summary>

### Alternative: Replace the activity when hiding it

`ActivitySettings` would store a changed copy instead of setting `visible`. Other code that changes an activity in place, such as the store's `ensureVisible()`, would need the same care.

### Alternative: Make the defaults read-only

Freezing the defaults would expose this kind of mistake early, but `restore()` would still have to copy them, or hiding an item after a Reset would fail.

</details>
