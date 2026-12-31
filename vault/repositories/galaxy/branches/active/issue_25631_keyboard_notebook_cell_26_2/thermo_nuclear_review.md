Run via Opus 5.6 at high effort.

# Thermo-nuclear code quality review

Acted on the one structural finding: the custom tool editor's hint no longer needs two wrapper elements around the editor. Three smaller comments were not acted on.

Not acted on:

- **`tab_to`'s `direction` is a plain `str`:** a typo such as `"backward"` silently tabs forward. The helper has to stay the same on all three branches, so changing it is one decision for all of them.
- **The two hints share a pattern but no component:** each is one `<small>` line. The notebook's follows the focus and the custom tool editor's never changes, so a shared component would save nothing.
- **"Tool definition." in the editor's label isn't localized:** neither are the other labels on that page.

The layout change was then checked in a browser: both tests of the editor's keys and documentation pane pass on Playwright and Selenium, and the hint shows below the editor.

<details>
<summary>Full review</summary>

**Verdict: approve, with the wrapper change below made.** This was a source read, with linters, `vue-tsc` and vitest run. No browser was run.

## Structural

**1. `CustomToolEditor.vue`: two wrapper elements only to fit one line of text under the editor (fixed).**

- The editor sat in a `d-flex flex-column h-100` box and a `tool-source flex-grow-1` box, which re-indented the whole block.
- The pane that holds the editor, in `CustomToolEditorWorkspace.vue`, is now the flex column. The class goes straight on the editor. The markup only gains lines now.
- **It also removes a trap when merging to `dev`.** `dev` changed the same block from `v-model` to `v-model:value`, because plain `v-model` leaves the editor empty once Vue's compatibility flag is off. The re-indented block conflicted there, and keeping this branch's side would have brought the old binding back. A trial merge now takes both changes with no conflict in that file.
- Why the layout should hold: the editor asks for the pane's full height and is allowed to shrink, and the hint keeps its line. The editor already resizes itself to its container.

## Comments

2. **`framework.py`, `tab_to`:** everything except `"backwards"` means forward. `Literal["forward", "backwards"]` would let mypy catch a typo. All current callers are correct.
3. **`MarkdownEditor.vue`:** still conflicts with `dev`, which replaced the editor switch with `GRadioGroup`. Keep the `data-description` on the new component, and check that `editor_mode_button` still finds its label.
4. **`CellCode.vue`, `showKeys`:** it relies on Ace's class names, because Ace has no event for focus on the code area. The browser test fails if they change.

## Checked and fine

- **`showKeys`:** one handler and one ref is still the smallest way to tell the three focus states apart.
- **`keysHint` in `CustomToolEditor.vue`:** a constant is right. The platform doesn't change, and the wording is true whether or not the shortcut has been used.
- **`isMac` and `platform_modifier_key()`:** both use the same check on the browser's user agent.
- **`has_focus_within`:** belongs in the shared mixin, since two test classes use it.
- **File sizes:** no file crosses 1,000 lines.

</details>
