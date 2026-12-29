---
upstream_base_branch: dev
parent_branch: stacked_checkbox_target_size
pr: 25554
pr_title: "Fix client accessibility failures and console warnings"
---
# Fix client accessibility failures and warnings found by the stories

- [PR #25554](https://github.com/galaxyproject/galaxy/pull/25554) (includes the parent's commit)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/fix_client_a11y_warnings)

## Status

[#25554](https://github.com/galaxyproject/galaxy/pull/25554) merged into `dev` 2026-12-28 as `c8a55993ef9`; the rest of this section predates the merge.

Reviewed by John and approved to open (2026-12-27) at `f8987288971`.

Open [#25554](https://github.com/galaxyproject/galaxy/pull/25554) into `dev`, not draft; upstream CI running.

Fork CI on `f8987288971` is green, except one macOS startup job that never got a runner.

## Final review

- [Description](pr_description.md), [titles](pr_titles.md), [labels](pr_tags.md), [checklist](pr_checklist.md)
- [Polish debrief](polish_debrief.md), with decisions left for John

## What it fixes

The stories on [`vitest_story_play`](../../active/vitest_story_play/index.md) fail axe in 109 of 592 cases without this branch, and 7 raise console warnings. These are the causes that lie in the client itself, one commit each:

- Cards, history items, activity settings, tool section titles: controls nested inside another button.
- Activity bar, job and dataset details: invalid list markup.
- Forms, tables, charts, progress bars, drilldowns: missing names and labels.
- Red buttons, page diffs, tool source attributes, code rows: contrast.
- Icon-only buttons and links under 24px; links in rendered HTML told apart by colour only.
- Multiselect: the listbox role sat inside the element that scrolls (added to the existing `vue-multiselect` patch).
- Warnings: `FormSelect` prop types, AG Grid in the paired list builder, `BFormInput` in the data dialog search.

## Checks

Type-check, lint, formatting and the specs of everything changed pass locally, and so do the new and related E2E tests with Playwright. The full unit and E2E suites run in fork CI. The history was rewritten, so the three story branches on top still sit on `56acc51099e` and need a rebase; interface changes for them are in [thermo_nuclear_review.md](thermo_nuclear_review.md).

## What people can notice

- Links in rendered HTML are always underlined; "(more)" and "(less)" in libraries are buttons.
- History item icons sit a few pixels further apart, and rows are about 3px taller while selecting. Deleting a collection is one menu button.
- Small icon-only buttons are at least 24px. Drilldown options sit 6 to 8px further right, workflow output labels about 8px.
- Tool section link and filter icons sit at the right edge of the row.
- Upload rows without parts no longer look clickable, and clicking a file in an upload batch no longer collapses the batch.
- Page proposal diffs show the last line of a page that doesn't end in a newline.
- Added and unchanged lines in diffs are darker.
- Screen readers announce a card by its title.

## Follow-ups

- Rebase the story branches on top.
- #25547's commit is in this PR until it merges.

PR screenshots are hosted on the fork's `pr-assets-fix_client_a11y_warnings` branch.

## Found and left alone

- Green, yellow and orange buttons at rest (3.1, 2.0 and 2.5:1) and `text-success` text: theme colours, John's or the design group's call. Transparent red buttons are 4.49:1 on `grey-100`.
- `DraggableSeparator` is a 6px target beside panels.
- Bar chart legend entries can't be reached by keyboard.
- `ActivityBar.vue` `onDragOver` never finds the drop position, because it reads an id its element doesn't have.
- Rows of a `FormValueList` have no names of their own; the list is named by its title.
- "Show full section" in tool search can list the wrong section: it matches `panel_section_name`, which is empty for a tool listed both inside and outside a section. Also on dev.
- History cards share ids with the cards in the closed "switch to history" dialog (axe `duplicate-id-active`). Same on dev; excluded by name in the new E2E check.
- `GCollapse` never finishes closing when it is closed within a few milliseconds of opening: an 8px strip and the content stay. Older bug in galaxy-ui; tests should wait for `details_expanded` before closing a history item.
- `GCard` stands for itself with an overlay button, history items with a focusable group. Unifying them is a design question.

## Decisions

- 2026-12-27 John: harden first, then polish.
- 2026-12-27 John: keep it as one PR, not split.
- 2026-12-27 John: from the [scope evaluation](scope_evaluation.md), add the remaining labels, tooltip and headers, the upload batch clicks and the axe checks in E2E. The activity bar drop was offered and not chosen.
- 2026-12-27 John: fixes that belong upstream get a branch ahead of the story work; the rest is fixed in the lane that owns it.
