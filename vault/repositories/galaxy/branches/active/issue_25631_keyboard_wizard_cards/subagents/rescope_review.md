# Review of the clickable table rows

Reviewed by a Claude Opus 5.6 subagent. It found one regression, fixed, and five nits. Three nits are fixed and the other two no longer apply.

- **Text in a row's button couldn't be selected in Firefox or Safari (fixed):** the button now lies over the cell and lets the mouse through, as in `SelectableCard`.
- **Fixed nits:** the existing per-row helper is reused (now `rowValue`), a table without `clickable-rows` gives no button, and with "Expand Tools" on, the dependency table's button is on the tool column.
- **No longer apply with the new button:** taller rows, and the button dropping below a label or status icon.

Nothing was left out. The focus is lost when a data library or folder opens, because the table is rebuilt; Tab still reaches the new rows, as the browser test shows.

<details>
<summary>Full review</summary>

**Verdict: sound, one real regression to fix before hand-off.** In Firefox and Safari, users can no longer select the text of a wrapped cell. That matters most for job IDs. Everything else is a cheap nit. The 43 related client test files pass (284 tests). I also ran short headless checks on static HTML pages in Chromium, Firefox and WebKit, with no Galaxy server or E2E tests. No worktree files changed.

## Bug

**Text in a row button can't be selected in Firefox or Safari**
- **Where:** `client/packages/ui/src/components/GTable.vue:924-938` (markup) and `:1182-1197` (style).
- **Scenario:** an admin double-clicks or drags over "Encoded Job ID" (`JobFields.js:2`) to copy it, and nothing is selected. The same happens to the job ID in `JobStepJobs`, whose own style sets `user-select: text` on clickable rows (`JobStepJobs.vue:230`), so selecting there is intended. It also affects library, folder, workflow and tool names.
- **Checked:** I used the commit's button CSS on a static page. Drag and double-click both select in Chromium. Both select nothing in Firefox and WebKit, while the same text outside a button selects in all three.
- **`user-select: text` is not enough:** on the button it fixes Firefox but not WebKit, even with the `-webkit-` prefix.
- **Suggested fix:** do what this branch's `SelectableCard.vue` already does, and put the button beside the content instead of around it. Render the slot once, outside the button:

```vue
<button
    v-if="hasRowButton(field, item)"
    type="button"
    class="g-table-row-button"
    :aria-labelledby="getCellId(props.id, field.key, getGlobalIndex(paginatedIndex))"
    :aria-expanded="..." />
<slot :name="`cell(${field.key})`" ...>
```

  The button gets `position: absolute; inset: 0; pointer-events: none`, and its `<td>` gets `position: relative`.
- **Tested on a static page in all three engines:** text selects, the mouse clicks the row once per click, Enter clicks it once, the button is named after the cell, and the row height doesn't change.
- **Side benefits:** it removes the duplicated slot and nits 2 and 3. A link in the cell would no longer be nested in a button.
- **Cost:** the button has no text of its own. `tab_to` (`lib/galaxy_test/selenium/framework.py:687`) matches on text or `aria-label`, and the second new `GTable` test reads `button.text()`. Both need adjusting. I haven't tried this in the real component.

**Smaller alternative:** add `user-select: text` and accept Safari. The job dialog also shows the ID in its header, outside any button.

## Nits

1. **Reuse:** `hasRowButton` (`GTable.vue:623`) repeats the existing `actionValue(value, item, fallback)` helper in the same file. `actionValue(field.rowButton, item, false)` does the same, and the helper could get a more general name.
2. **Row height:** `min-height: 24px` makes single-line rows a few pixels taller (20 to 26px on my page, including 2px of cell padding). In the two upload tables only folder rows have the button, so check that folder and file rows still match.
3. **Not hit today:** a full-width block button drops below the floated label in `stacked` tables (confirmed on a static page), and would also drop below a `statusIcon`. No table with `rowButton` uses either.
4. **`ResolutionIndex` with "Expand Tools":** there is one row per tool, but the button is on Requirement. Many buttons then share a name, such as "no requirements defined". Put `rowButton` on the `tool` field added in `fields()` in that mode, and on `requirement` otherwise.
5. **Dead button:** `rowButton` on a table without `clickable-rows` gives a button that does nothing. No table does this now. Checking `props.clickableRows` would prevent it.

## Checked, no problem found

- **One action per click:** the button has no handler, so the click reaches the row once. `SelectionList` is the only user that can also select on row click, and it gives no button when `selectable`.
- **Cell contents:** no wrapped cell holds a link, checkbox, tooltip trigger or other control. `TrsSearch` correctly uses the name, not the description, which can contain links.
- **Look:** alignment, wrapping of long names and the hover underline match unwrapped cells in all three engines.
- **Unnamed buttons:** none found. Requirements and dialog labels have fallback text. `TrsSearch` has none, but none of the 100 Dockstore Galaxy workflows I fetched lacks a name. I couldn't check WorkflowHub.
- **`aria-expanded`:** it follows `rowDetailsShown` through `isRowExpanded`. Using a string is right, because `@vue/compat` drops an attribute that is `false`.
- **Tool Shed:** unaffected, since the field is opt-in and the focus ring has a fallback colour.
- **Focus (from reading the code):** `DataLibraryUpload` rebuilds its table when a library or folder opens, so focus is lost there. The new browser test tabs on from that point. `RemoteFilesUpload` reuses rows by index, so focus stays at the same position if that row is still a folder. Neither blocks the keyboard.
- **Selectors:** nothing in `navigation.yml` or `lib/galaxy_test` relies on the removed markup or the old `JobStepJobs` columns. State is still the last column, so its `td:last-child` style holds.
- **Coverage:** every `clickable-rows` table has a row button or another control in each row. `LibraryFolder` and `RemoteFileBrowserContent` rightly don't use it.
- **API:** a per-field flag that also takes a function fits GTable's conventions, such as `selectCheckboxTitle` and the row actions.
- **Tests:** none were weakened.

</details>
