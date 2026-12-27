---
upstream_base_branch: dev
child_branches: vitest_story_foundation
---
# Keep stacked checkboxes, switches and radios 24px apart

- [Open PR](https://github.com/galaxyproject/galaxy/compare/dev...jmchilton:galaxy:stacked_checkbox_target_size?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/stacked_checkbox_target_size)

## Status

Polished (2026-12-27, gx_standing session) and waiting for John's final review at `fb9c5c3aa8f`.

No PR yet.

Fork CI on `fb9c5c3aa8f` is queued.

## For review

[PR description](pr_description.md) · [titles](pr_titles.md) · [tags](pr_tags.md) · [polish debrief](polish_debrief.md) · [implementation debrief](implementation_debrief.md) · [screenshots](screenshot_debrief.md)

## The bug

Stacked `GCheckbox` and `GRadio` rows were as tall as their text: 20.4 px at the default size, 18 px at `small`. The inputs are 12 to 18 px tall there, so axe's `target-size` rule (WCAG 2.2 AA, 2.5.8) fails: a smaller target needs 24 px between centres.

Measured in Chromium with throwaway stories on [`vitest_story_foundation`](../vitest_story_foundation/index.md): the export include options, plain stacks of switches and of checkboxes, small switches, `GCheckboxGroup` stacked and wrapped, and `GRadioGroup` stacked all failed. All seven pass with `min-height: 24px` on the shared label.

## Decisions

- 2026-12-27 John: do the accessibility fix in its own bug-fix branch, harden and polish it, rebase `vitest_story_foundation` onto it, then continue there.
- Fixed in the shared components and not with a gap in `ExportIncludeOptions`: tool form multi-selects, sharing and embed settings and the Tool Shed install dialog stack them the same way.
- Based on dev, where the export options use `GCheckbox`, and so the foundation can sit on it.

Worktree: `~/projects/worktrees/galaxy/branch/stacked_checkbox_target_size` (`git worktree add`, not ghwt).
