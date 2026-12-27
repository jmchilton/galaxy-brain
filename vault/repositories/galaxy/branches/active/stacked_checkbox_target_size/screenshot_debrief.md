Run via claude-opus-5-6 at high effort.

Screenshots successfully obtained. One layout was slightly worse, the workflow run form boolean with help text (see "Worse"); the suggested fix was then applied in `87b7e3e9448`.

## How this was run

The process asks for Selenium or Playwright tests. This run used throwaway Storybook stories instead, because the change is layout only, it shows up in many screens, and the machine is short on disk for a Galaxy server.

- Stories ran in headless Chromium through Vitest browser mode, in the `vitest_story_foundation` worktree at `ad0f8d216dd` (same dev base, without the fix). That is "before".
- "After" is the same stories with the three files of `c01bb09f578` checked out temporarily. The filter row was also captured with only `263cf4f51cc`.
- 45 scenes were measured and every before/after pair was looked at. The 19 images below are the useful ones. The stories are deleted and the worktree is back at `ad0f8d216dd`.
- Only Chromium was used, at the default theme and font size.

## Images

All in `screenshots/` (gitignored). Each file shows before and after together.

| File | Shows |
| --- | --- |
| [export-include-options](screenshots/export-include-options-before-after.png) | Export wizard include options |
| [tool-form-check-radio](screenshots/tool-form-check-radio-before-after.png) | `FormCheck`, `FormRadio`, boolean and text in a tool form |
| [sharing-page](screenshots/sharing-page-before-after.png) | `SharingPage` switches |
| [workflow-embed-settings](screenshots/workflow-embed-settings-before-after.png) | `WorkflowEmbed` settings |
| [toolshed-install-dialog](screenshots/toolshed-install-dialog-before-after.png) | `InstallationSettings`, advanced settings open |
| [checkbox-group-stacked-sizes](screenshots/checkbox-group-stacked-sizes-before-after.png) | `GCheckboxGroup` stacked: small, medium, large |
| [groups-wrapped-sizes](screenshots/groups-wrapped-sizes-before-after.png) | Checkbox, switch and radio groups wrapped, three sizes |
| [filter-menu-compact-row](screenshots/filter-menu-compact-row-before-after.png) | Advanced search checkboxes: before, minimum height only, final |
| [workflow-run-form-boolean](screenshots/workflow-run-form-boolean-before-after.png) | Run form boolean with short, long and no help. **Worse with help** |
| [workflow-run-form-boolean-realigned](screenshots/workflow-run-form-boolean-realigned.png) | The same with the suggested fix (after only) |
| [drilldown-tree-checkbox](screenshots/drilldown-tree-checkbox-before-after.png) | Drilldown tree, multiple |
| [drilldown-tree-radio](screenshots/drilldown-tree-radio-before-after.png) | Drilldown tree, single |
| [table-selectable-compact](screenshots/table-selectable-compact-before-after.png) | `GTable` selectable, compact |
| [grid-list](screenshots/grid-list-before-after.png) | `GridList` with batch selection |
| [upload-links-table](screenshots/upload-links-table-before-after.png) | Upload table with small option checkboxes |
| [remote-files-table](screenshots/remote-files-table-before-after.png) | Remote file browser |
| [sharing-indicator-table](screenshots/sharing-indicator-table-before-after.png) | `SharingIndicator` in normal and compact tables |
| [selectable-cards](screenshots/selectable-cards-before-after.png) | `GCard` selection, no change |
| [button-radios-unchanged](screenshots/button-radios-unchanged-before-after.png) | Button-mode radios, no change; a compact filter checkbox at the bottom |

## Worse: workflow run form boolean with help

`FormElement.vue` puts an unlabelled switch and the help text in a `d-flex align-items-start` row. The label is now 24 px tall and centres the switch in it, but the help text still starts at the top. The switch moves down 3 px against the first line.

| | Before | After | Suggested fix |
| --- | --- | --- | --- |
| Switch centre below the first line's centre (line box) | -1.2 | +1.8 | 0 |
| The same, against the glyph box | -0.5 | +2.5 | +0.7 |
| Row height, short help | 20.4 | 24 | 24 |

It is noticeable with one line of help, where the switch looks low. With several lines it is hard to spot. Suggested fix, on the help text in that row only: `margin-top: calc((24px - 1lh) / 2)`. It was tried in a story and lines the switch up with the first line, for short and long help. Applied since, in `87b7e3e9448`; switch and help centres were measured within 0.6 px.

## Measurements

Pixels. "Offset" is the input's centre minus the centre of the text's glyph box, positive when the input is lower. Labels inside the components sit at 0.7 at the default size, because the font's glyph box is not centred in its line, so 0.7 to 0.9 means centred.

### Rows

| | Before | After |
| --- | --- | --- |
| Row, small | 18 | 24 |
| Row, default size | 20.4 | 24 |
| Row, large | 24 | 24 |
| Input against its own label | same | same in every scene |
| Width or horizontal position | same | same in every scene |

### Total height of a layout

| Layout | Before | After | Change |
| --- | --- | --- | --- |
| Export include options (3 rows) | 143.2 | 154.0 | +10.8 |
| Tool form (4 options and select all, 4 radios, 1 boolean) | 471.8 | 506.1 | +34.3 |
| Sharing page | 246.2 | 253.4 | +7.2 |
| Workflow embed settings | 311.9 | 333.6 | +21.6 |
| Page embed settings | 196.6 | 203.8 | +7.2 |
| Install dialog | 494.0 | 512.5 | +18.5 |
| Notification category | 169.9 | 180.8 | +10.8 |
| List header column menu (4 rows) | 174.1 | 186.8 | +12.8 |
| List header bar, cards, theme selector, column filter menu | | | 0 |
| Button-mode radios, all sizes | | | 0 |

### Inputs beside text outside their label

| Layout | Row height before | after | Offset before | after |
| --- | --- | --- | --- | --- |
| Filter row, `263cf4f51cc` only | 20.4 | 24 | 2.6 | 4.0 |
| Filter row, `c01bb09f578` | 20.4 | 24 | 2.6 | 0.9 |
| `GTable` header | 45.9 | 49.5 | 0.4 | -1.8 |
| `GTable` header, compact | 31.5 | 35.1 | 0.4 | -1.8 |
| `GTable` body | 45.9 | 49.5 | 1.1 | 0.7 |
| `GTable` body, compact | 31.5 | 35.1 | 1.1 | 0.7 |
| `GridList` header | 34 | 42 | 1.1 | 1.1 |
| `GridList` body | 52.4 | 52.4 | 0 | 0 |
| Remote files body | 31.6 | 34.6 | 0.4 | 0 |
| `SharingIndicator` table | 49.9 | 52.9 | -2.5 | -1.0 |
| Upload table body, against the name field | 51.1 | 51.1 | -1.7 | -0.2 |

- **Filter row:** the predicted 2, 4 and 0 px hold for line boxes; the glyph-box figures are 2.6, 4.0 and 0.9. The final state looks right, and better than before the fix.
- **Table headers:** header cells are bottom-aligned, so the checkbox is now 1.8 px above the caption's centre. It is hard to see and needs no change.
- **`GridList` header:** grows 8 px, the only single row that grows by more than 6, because the checkbox's `m-2` margins add to the 24 px. It stays aligned.
- **Tables:** compact selectable tables fit about 10% fewer rows in the same height.

### Drilldown tree

Same in checkbox and radio mode, nested and leaf rows.

| | Before | After |
| --- | --- | --- |
| Caret centre minus input centre | 0.02 | 0 |
| Input centre minus its text's centre | 0.7 | 0.7 |
| Row pitch | 20.8 | 24.0 |

The caret alignment from PR #24260 holds. Its tighter pitch does not: 24.0 is also above the 23.08 it started from.

## axe `target-size`

Number of failing elements.

| Layout | Before | After |
| --- | --- | --- |
| Export include options | 3 | 0 |
| Checkbox, switch columns; checkbox, radio groups stacked | 6 each | 0 |
| Groups wrapped | 18 | 0 |
| `FormCheck`, `FormRadio` | 4 each | 0 |
| Tool form | 8 | 0 |
| Workflow embed, page embed | 6, 2 | 0 |
| Sharing page, notification category | 2 each | 0 |
| Install dialog | 5 | 0 |
| Directory picker options (reproduced) | 5 | 0 |
| Drilldown tree, checkbox | 11 | 6 |
| Drilldown tree, radio | 10 | 6 |

Eight stack stories also ran the full rule set from `preview.ts` with `test: "error"`: all eight failed before and passed after.

**Existing problem, not from this fix:** the six drilldown failures left are the three carets (18 x 15.6 px) and the three inputs beside them, whose centres are 18 px apart. They fail before the fix too, and a minimum height cannot fix a horizontal gap.

## Reproduced instead of mounted

These copy the component's markup and classes into the story, as the real one needs a store, route or page around it: the `HistoryOptions` delete dialog, `LibrariesList` toolbar, `UploadPanel` and `UploadMethodView` headers, `OnCompleteActions`, the `WorkflowRunFormSimple` settings rows, `CollectionCreatorSourceOptions`, `DatasetCopy` list, `DirectoryDatasetPicker` options and the `FormData` linked switch. `SharingIndicator` is the real component in a table made for the story. Everything else was mounted with mocked API answers. None of the reproduced layouts ended up misaligned.
