Acted on the review's findings 1 to 4 and one edge case it raised. The remount this branch removes had also been hiding pages left over in the store, so the first version of the fix still lost text after **Create Report**.

Not acted on:

- **`createPage` can clear another load's loading flag** (finding 5): every caller navigates after a successful create, so at most a brief blank. Not reproduced.
- **A failed list request now shows an error above a working editor** (finding 6): the message is true and dismissible.
- **`savePage` marks text typed during a save as saved**: left to the scope evaluation.

<details><summary>Review</summary>

Reviewed `76724bff585` by mounting the real components and store with held API answers.

1. **High, fixed.** The editor opened on a page left in the store (after `createPage`, or after a display-only view, which skips `$reset`), and the GET then replaced what was typed. `PageEditorView` now clears the store before loading.
2. **High, regression, fixed by the same change.** Viewing X and then opening Z showed X's text, editable, at Z's URL; if Z failed to load, saving would have written to X.
3. **Medium, existing, fixed.** A display-only view awaited the page list before loading its page, so the load could start after the view was gone and count as the newest. Both requests now start together.
4. **Low, fixed.** The history panel's notebook button can leave the store on another history, and a copy would be created there. `handleEdit` sets the context again.
5. **Low, not acted on.** See above.
6. **Low, not acted on.** See above.

Edge case, fixed: the invocation id now stays in the store context, so copying an *empty* report from the editor would have been filled in from the runtime report. `createPage` prefills only when no content is given.

Checked and fine: Vue 2.7 runs the old view's unmount hooks before the new view's `onMounted`; `isLoadingPage` settles on success, failure, supersede, clear and reset; each half of the fix has tests that fail without it; `utils/lastQueue.ts` doesn't fit because it waits for the running request.

</details>
