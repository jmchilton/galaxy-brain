# Implementation debrief: stacked_checkbox_target_size

STATUS: READY. One commit, `fb9c5c3aa8f`, on dev `7a37cb6d63d`.

## What it does

- `GCheckbox` and `GRadio` (outside button mode) get `min-height: 24px` on their label, so stacked rows keep input centres 24 px apart and pass axe's `target-size` rule.
- Two rows put text beside the control instead of in its label, and are aligned to the taller label: the compact list filters (`FilterMenuBoolean.vue`) and workflow run form booleans with help (`FormElement.vue`).

## Choices

- Shared components, not a gap in `ExportIncludeOptions`: seven layouts failed the same way, and a gap of 0.25rem still fails at the small size.
- It reverses a deliberate choice: `cdc3ed5064f`, `cf771b5285d` and `6ce235b8ae3` (October 2026, itisAliRH) removed row gaps to keep BootstrapVue's row height. The caret alignment from #24260 is kept.
- No automated test here: happy-dom has no layout, and Selenium's axe leaves `target-size` off. The wizard stories on `vitest_story_foundation` enforce it for switches.

## Hardening

| Step | Result |
| --- | --- |
| Test challenges, E2E polish, performance | Not applicable: no new tests, queries or fetching |
| [Codex review](codex_review.md) | Rule upheld; compact filter caption fixed |
| Strict maintainability review | Skipped: 15 added lines, no plumbing |
| [Refactor baseline](baseline_refactor.md) | None |
| [Scope evaluation](scope_evaluation.md) | Keep as is; made at `c01bb09f578`, before the run form fix |
| [Screenshots](screenshot_debrief.md) | 19 images; the run form regression they showed was then fixed and measured (switch and help centres within 0.6 px) |

Checks on the final commit: type-check, prettier and eslint pass; 51 related unit test files, 521 tests pass; seven stacks pass axe in Chromium. The full unit suite was left to fork CI.

## Known leftovers

- The drilldown caret in tool forms still fails `target-size`, as before.
- `GridList` headers grow by 8 px because the checkbox also has `m-2` margins.

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/stacked_checkbox_target_size/differential-review/snapshots/20261227T001756Z-hardening-fb9c5c3aa8f5.json
  hardening @ fb9c5c3aa8f5 vs origin/dev (merge-base 7a37cb6d63d3)
  since 20261227T000257Z-implementation-263cf4f51cc8:
    commits: 0 same, 0 rebased, 0 changed, 1 new, 1 dropped
    hunks:   0 carried, 2 changed, 3 new, 0 dropped
    new     fb9c5c3aa8f5 Keep stacked checkboxes, switches and radios 24px apart
```
