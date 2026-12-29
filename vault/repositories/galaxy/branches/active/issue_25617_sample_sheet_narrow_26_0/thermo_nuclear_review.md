Run via Opus 5.6 (claude-opus-5-6) at high effort.

Acted on finding 1, as its own commit: the wizard's step numbers, next, back and submit all use the list of steps that apply. A new unit test, committed first as a baseline, passes before and after it.

Not acted on:

- **Leftover flex rule in `PasteData` (2).** It was there before, and removing it would stretch the jagged data warning.
- **A step's `width` does nothing (3).** Not from this branch; better cleaned up on `dev`.
- **`test_custom_tools.py` on `dev` can use `set_window_size` (4).** A note for merging forward.

**Verdict:** no blockers. One change is worth making first: `GenericWizard.vue` now has a list of visible steps, but its step number and navigation functions still work out which steps to skip on their own. Using the list everywhere deletes about 40 lines. The rest is small or a follow-up.

<details><summary>Review</summary>

Reviewed a1df31f374b against `origin/release_26.0` by reading the code, including the installed VueUse and Bootstrap sources. No Galaxy tests or browsers were run.

## 1. Medium: `visibleSteps` should replace the other skip logic

`client/src/components/Common/Wizard/GenericWizard.vue:78-148,175-183`

The branch adds `visibleSteps`, but the component still answers "which steps count?" in four other places:

- `determineDisplayStepIndex(index)` (130) counts the visible steps before `index`. That is now the step's position in the `v-for`.
- `dynamicIsLast` (78), `goNext` (96) and `goBack` (116) each have their own `while` loop over skippable steps.

Each visible step also carries its index among all steps, only to feed these helpers. `isStepDone(index)` is the same comparison as VueUse's `isAfter(id)`, which the template already uses for the line.

Change:

```ts
/** The steps that apply, in order. */
const visibleSteps = computed(() => {
    const steps: [string, WizardStep][] = Object.entries(props.use.steps.value);
    return steps.map(([id, step]) => ({ id, step })).filter(({ step }) => !step.isSkippable());
});
const nextStep = computed(() => visibleSteps.value.find(({ id }) => props.use.isBefore(id)));
const previousStep = computed(() => visibleSteps.value.filter(({ id }) => props.use.isAfter(id)).at(-1));

function goNext() {
    if (props.use.current.value.isValid()) {
        if (nextStep.value) {
            props.use.goTo(nextStep.value.id);
        } else {
            emit("submit");
        }
    }
}

function goBack() {
    if (previousStep.value) {
        props.use.goTo(previousStep.value.id);
    }
}

function allStepsBeforeAreValid(position: number): boolean {
    return visibleSteps.value.slice(0, position).every(({ step }) => step.isValid());
}
```

In the template: `v-for="({ id, step }, position) in visibleSteps"`, `position + 1` for the number, `props.use.isAfter(id)` for done, and `!nextStep` for `dynamicIsLast()`. Delete `determineDisplayStepIndex`, `dynamicIsLast` and `isStepDone`.

**Same behavior.** I compared the old and new number, last step, next and back logic for every combination of skipped steps in wizards of one to seven steps. They differ in one case: when every earlier step is skipped, the old `goBack` runs past the start and wraps around to the end of the list. No wizard can reach that today, because every wizard's first step is always shown.

**Caching is safe.** `visibleSteps` only updates when something reactive changes. Every `isSkippable` in the seven wizards reads refs, computed values, props or reactive objects.

**Cost when merging to `dev`.** `GenericWizard.vue` already conflicts there. `dev` changed one line of `dynamicIsLast`, which adds a conflict resolved by taking this version. Its new `aria-label` becomes `` `${position + 1}: ${step.label}` ``, and its `GenericWizard.test.ts` checks that label.

**Recommendation:** do it here, as its own commit. If the navigation part feels like too much for a release branch, still replace `determineDisplayStepIndex` and `isStepDone`, which this branch made redundant.

## 2. Low: leftover flex rule in `PasteData`

`client/src/components/Collections/wizard/PasteData.vue:55-58`

The earlier round raised this and the rule is still there. `display: flex; flex-flow: row wrap` belonged with the negative margins and minimum width that this branch removes. The dropzone is already full width.

**Recommendation:** delete the `.paste-data` rule. The jagged data warning would then fill the width instead of fitting its text. If that look is unwanted, keep the rule.

## 3. Low, not from this branch: a step's `width` does nothing

`client/src/components/Common/Wizard/GenericWizard.vue:150-157,194`, `useWizard.ts:33`, `BuildFileSetWizard.vue:125`

`bodyStyle` puts a step's `width` on `.step-body`, which also has Bootstrap's `w-100`. That class is `width: 100% !important`, so it always wins. `hackBodyWidth` has no users. Meanwhile each full width step marks its own wrapper, as this branch does twice more.

**Recommendation:** leave it here. On `dev`, delete `bodyStyle`, `hackBodyWidth` and the one `width: "100%"`, or make `width` stretch the step's content and drop the wrapper classes.

## 4. Merging forward: `set_window_size` has a caller waiting on `dev`

`lib/galaxy_test/selenium/test_custom_tools.py:45-48` on `dev` picks a browser backend to resize the window, which is what the new driver method hides.

**Recommendation:** replace those four lines with `self.set_window_size(1600, 1000)` when merging to `dev`. Release 26.0 has no other caller to convert.

## Checked, no change needed

- **`minWidth: READABLE_COLUMN_MIN_WIDTH` in four grids.** It repeats, but it is AG Grid's own setting, it lets Discard and Status declare 65 px, and `dev`'s `FetchGrid` works the same way.
- **`useAgGrid`'s default.** Matches `dev` apart from `columnApi`. `RuleGrid` still passes its own function.
- **Source cards, `columns: 3 160px`.** A CSS grid would drop the `break-inside` rule, but it would reorder the cards at normal widths. `break-inside` is needed below 576 px, where Bootstrap stops making the cards `inline-block`.
- **`w-100` on the source and paste steps.** Stretching every step in `GenericWizard` would left-align content that is centered today, in seven wizards.
- **`.sheet-options` instead of `BRow`/`BCol`.** Bootstrap's columns follow the window's width, not the panel's, so wrapping flex items are the right tool.
- **`set_window_size` on the drivers.** It is in the protocol, both backends and the proxy, with a unit test. The browser fixtures are per test, so the size doesn't leak.
- **File sizes.** No file crosses 1,000 lines. `GenericWizard.vue` shrinks from 358 to 339, and the new tests have their own file.

</details>
