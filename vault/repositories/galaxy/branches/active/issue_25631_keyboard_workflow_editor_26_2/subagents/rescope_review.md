# Review of the focus changes

Reviewed by a Claude Opus 5.6 subagent. It found one bug, fixed. Of the rest, one point was not acted on.

- **Holding Enter on Disconnect or Close reopened the settings (fixed):** the step's button now ignores the repeats of a held key.
- **A cleared label gave an empty name (fixed):** in the connection menu and in the settings' title.
- **Both nits (fixed):** no focus call in read-only graphs, and the menu tests unmount.

Not acted on:

- **Closing or disconnecting with the mouse also moves the focus to the step:** no ring shows, but the next Enter or Space opens the step. Limiting it to keyboard clicks could lose the focus for screen readers that send mouse-like clicks.
- **Maximize, minimize and removing a step also lose the focus:** older than this branch and outside its scope.

<details>
<summary>Full review</summary>

**Verdict: good to keep, with one small real bug to fix first (held Enter).** Two low-severity items and a few nits follow. No tests were weakened. The four touched vitest files pass (27 tests), and eslint gives 0 errors on the changed files. No security findings.

I didn't run the Selenium test or start any server. For the focus questions I loaded a tiny inline HTML page in headless Chromium, Firefox and WebKit. It mimics the focus calls; it isn't Galaxy itself.

## Real bug

**1. Holding Enter on Disconnect or Close (re)opens the settings.** `NodeInput.vue:173`, `NodeInspector.vue:67`, `Node.vue:23`
- **Scenario:** Enter fires the click on keydown and the focus moves at once to the step's button. The next key repeat then clicks that button. Disconnecting an input opens the step's settings, and closing the settings reopens them.
- **Evidence:** the Disconnect case happened in all three engines on the mimic page. Close follows the same path, but I only read that one.
- **Why fix it:** `06c5fed2396` on this branch already guards the same problem in the connection menu (`onActivationKey` checks `event.repeat`). Before this commit the focus fell to the body, so this is new.
- **Fix, on the step button only:** `@keydown.enter="$event.repeat && $event.preventDefault()"`. That covers both callers. Space isn't affected, because it clicks on keyup.

## Low severity

**2. Closing or disconnecting with the mouse also moves the focus to the step's button.** Same two call sites.
- **Effect:** no focus ring appears in any of the three engines, even after typing in the panel first. But the next Space or Enter opens the step, with nothing on screen to explain it. Before, the focus fell to the body and the key did nothing.
- **Your call:** returning the focus after a close is normal practice, so leaving it is defensible. To make it keyboard-only, call `focusStepButton` only when `event.detail === 0`. Some screen readers may send clicks with a non-zero detail, so check that first.
- **Debrief:** it only says that a mouse click on a step doesn't move the focus. It should mention these two cases if they stay.

**3. A cleared label still gives an empty name.** `ConnectionMenu.vue:105`
- **Cause:** clearing the label field stores `""`, which `??` keeps, so the menu says "input1 in step 2: ".
- **Fix:** use `||`, as `Node.vue`'s title and #25498 do. That also avoids a needless difference from #25498.
- **Same problem:** `NodeInspector.vue:63` has the same `??`, and it now feeds the new "Settings of step 2: " label too.

## Nits

- `Node.vue` `onActivateButton` also runs in read-only graphs, which have no settings panel. It's harmless today; an `if (!props.readonly)` would make the intent clear.
- `NodeOutput.test.ts`: `mountOutput` now attaches to `document.body` but never unmounts, so graphs pile up between tests. Unmount them after each test.

Nearby and older than this commit, so optional: the maximize and minimize buttons replace each other (`v-if`/`v-else`), so using one by keyboard should lose the focus. Removing a step by keyboard does too. Neither is in the stated goal.

## Checked, no problem found

- **Repeated IDs:** `open-step-N` can repeat, for example when the editor's Workflows panel previews a workflow. That preview is a native modal `<dialog>`, so the editor behind it can't take the focus, and it unmounts on close. Only the editor renders `#step-settings`, and only editor components call `focusStepButton`.
- **Timing:** `activeNodeId` is set synchronously and nothing prompts first, so one `nextTick` is enough. When the step changes with the panel open, the same section is reused with an updated label.
- **Hotkeys:** undo/redo and Ctrl+1 to 9 are global. I found no copy, paste or delete key handlers in the editor that depend on the focus.
- **Escape:** no other Escape listener in the editor competes. The menu closes through its existing focus watcher. A repeated Escape lands on Connect output, outside the menu, so `leaveMenu` isn't emitted again.
- **Event casing:** `@leaveMenu` matches the existing `@closeMenu`, and the unit test exercises it.
- **`tabindex="-1"` on the panel:** clicking plain text in it now focuses the panel, without a ring. Bootstrap's reset also hides the outline there. Keyboard opening shows the default outline, probably clipped on the right edge.
- **`preventScroll`:** right here, since scrolling would shift the canvas container. If the step was panned out of view, the focus is off screen until the user moves on.
- **Maximized view:** closing it resets the general maximized state and focuses the step the same way.
- **Reuse:** I found no focus helper that fits. `FormRepeat.vue` uses the same `getElementById(...)?.focus()` pattern, so `modules/stepFocus.ts` is reasonable.
- **Tests:** from reading them, the five new unit cases would all fail without the change.

</details>
