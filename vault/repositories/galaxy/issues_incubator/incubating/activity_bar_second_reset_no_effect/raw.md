# Resetting the Activity Bar a second time restores nothing

Found 2027-01-01 on branch `selenium_activity_bar_tests` (dev at 83f14d24a3d): suspected by a review subagent from reading, then confirmed with a throwaway Selenium (Chrome 159) test. Not tried by hand.

## Reproduce

1. Log in, open More in the Activity Bar.
2. Hide Libraries with its star. Libraries leaves the bar.
3. Reset, confirm. Libraries is back (this works, and the branch's `test_reset_restores_default_activities` covers it).
4. Hide Libraries again. It leaves the bar.
5. Reset, confirm. Expected: Libraries is back. Actual: it stays hidden (probe timed out waiting for `#activity-libraries`).

A page reload in between probably clears it (untested): the defaults are module state.

## Cause (by reading)

`client/src/stores/activityStore.ts`:

```ts
function restore() {
    activities.value = currentDefaultActivities.value.slice();
}
```

`slice()` copies the array, not the activity objects. After a Reset the store's activities are the same objects as `defaultActivities` in `activitySetup.ts` (or the custom defaults in the workflow editor). `ActivitySettings.vue` `onFavorite` does `activity.visible = !activity.visible`, so it now mutates the defaults, and the next `restore()` copies the mutated defaults back. `sync()` does copy (`{ ...sourceActivity, visible: a.visible }`), which is why the first Reset works.

The same aliasing means other code reading `defaultActivities` after a Reset sees the user's changes.

## Fix direction

Copy the objects in `restore()` (`map((a) => ({ ...a }))`), as `sync()` does.

## Tests

`activityStore` Vitest covers sync only. An E2E or store test: hide, reset, hide, reset, expect the default again.
