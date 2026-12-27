---
upstream_base_branch: dev
parent_branch: stacked_checkbox_target_size
child_branches: vitest_story_foundation
---
# Fix client accessibility failures and warnings found by the stories

- [Open PR](https://github.com/galaxyproject/galaxy/compare/dev...jmchilton:galaxy:fix_client_a11y_warnings?expand=1) (includes the parent's commit)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/fix_client_a11y_warnings)

## Status

Being hardened, then polished (2026-12-27, gx_branches session), starting from `56acc51099e`.

No PR.

Fork CI on `56acc51099e` is green, Playwright and integration Selenium included; the macOS startup jobs were cancelled.

## What it fixes

The stories on [`vitest_story_play`](../vitest_story_play/index.md) failed 124 accessibility checks and raised 7 console warnings. These are the causes that lie in the client itself, one commit each:

- Cards, history items, activity settings, tool section titles: controls nested inside another button.
- Activity bar, job and dataset details: invalid list markup.
- Forms, tables, charts, progress bars, drilldowns: missing names and labels.
- Red buttons, page diffs, tool source attributes, code rows: contrast.
- Icon-only buttons and links under 24px; links in rendered HTML told apart by colour only.
- Multiselect: the listbox role sat inside the element that scrolls (added to the existing `vue-multiselect` patch).
- Warnings: `FormSelect` prop types, AG Grid in the paired list builder, `BFormInput` in the data dialog search.

## Checks

Full unit suite at `56acc51099e`: 821 files, 7,289 passed, 1 skipped. Type-check (client and `packages/ui`), lint and prettier pass. Shift-click ranges were compared with the old cards using real mouse input in Chromium. The Playwright run in fork CI passes, including the edited `test_rendered_markup.py`.

## What people can notice

- Links in rendered HTML are always underlined; "(more)" and "(less)" in libraries are buttons.
- History item icons sit a few pixels further apart, and rows are about 3px taller while selecting. Deleting a collection is one menu button.
- Small icon-only buttons are at least 24px. Drilldown options sit 6 to 8px further right, workflow output labels about 8px.
- Tool section link and filter icons sit at the right edge of the row.
- Upload rows without parts no longer look clickable.
- Diff colours are darker.
- Screen readers announce a card by its title.

## Before a PR

- Finish hardening and polishing.

## Found and left alone

- Green, yellow and orange buttons at rest (3.1, 2.0 and 2.5:1) and `text-success` text: theme colours, John's or the design group's call. Transparent red buttons are 4.49:1 on `grey-100`.
- `DraggableSeparator` is a 6px target beside panels.
- Bar chart legend entries can't be reached by keyboard.
- `ActivityBar.vue` `onDragOver` never finds the drop position, because it reads an id its element doesn't have.
- `FormRecordFieldDefinitions`: "move up" has a "move down" tooltip. `FormValueList` rows, "Height" in the visualization settings and "Action Links" in the broadcast form have no connected label.
- The select column in the root of `RemoteFileBrowserContent` has an empty header.
- "Show full section" in tool search can list the wrong section: it matches `panel_section_name`, which is empty for a tool listed both inside and outside a section. Also on dev.
- `GCard` stands for itself with an overlay button, history items with a focusable group. Unifying them is a design question.

## Decisions

- 2026-12-27 John: harden first, then polish.
- 2026-12-27 John: keep it as one PR, not split.
- 2026-12-27 John: from the [scope evaluation](scope_evaluation.md), add the remaining labels, tooltip and headers, the upload batch clicks and the axe checks in E2E. The activity bar drop was offered and not chosen.
- 2026-12-27 John: fixes that belong upstream get a branch ahead of the story work; the rest is fixed in the lane that owns it.
