# Initial implementation debrief

The pasted sample sheet form now fits an 800 px window: the paste box is as wide as its wizard step, and table columns stop shrinking at 125 px and scroll sideways.

## Changes

- `PasteData.vue`: dropped `min-width: 576px` and the `-15px` side margins. Both wizards that render it (`SampleSheetWizard.vue`, `BuildFileSetWizard.vue`) give its wrapper `w-100`, because the wizard step centres its content and would otherwise shrink the box to the textarea's default width.
- `useAgGrid.ts`: fitting columns to the grid's width is now the default, with a floor. Four components had their own copy of that function: `SampleSheetGrid`, `DisplayCollectionAsSheet`, `PairedOrUnpairedListCollectionCreator`, `FetchGrid`. `dev` already has this default, without a floor.
- Tests: a baseline E2E test at the default window size and one at 800 px. They check that the paste box stays inside its step and that a header and a sample name aren't cut off.

## Decisions

- **Target `release_26.0`.** 25.1.0 was released 2025-12-12, just past one year; 26.0 is the oldest supported release with the bug, and the fix is small and client-only.
- **125 px, not the 100 px `FetchGrid` uses on `dev`.** Measured: `SRR5680996` needs 108 px with cell padding, "Condition" 123 px, "Replicate" 120 px. At 100 px the names still read "SRR568…", so rows couldn't be told apart.
- **A column's own `width` is its floor.** AG Grid applies a minimum passed to the fit over a column's declared width, so the paired list builder's 65 px Discard and Status columns would have grown to 125 px at normal window sizes.
- **On wide windows the paste box now fills the step.** On 26.0 it was 576 px wide at any window size.

## Measured with the fix

| Window | Paste box | Wizard step | Columns |
| --- | --- | --- | --- |
| 1400 | 186 to 1003 | 163 to 1026 | 203 to 204 |
| 1280 | 186 to 883 | 163 to 906 | 173 to 174 |
| 1000 | 186 to 603 | 163 to 626 | 103 to 104, before the floor went from 100 to 125 |
| 800 | 186 to 403 | 163 to 426 | 125 (100 before the floor was raised) |

Before the fix, the box ran from 13.5 to 575.5 at 800 px, in a step from 163 to 426. The paired list builder: 136, 161, 65, 65 at 1280 px and 125, 125, 65, 65 at 800 px.

## Checked

- Both layout tests pass under Playwright. Before the fix, an earlier form of the narrow test, checking the same paste box edges, failed on the paste box; it stopped there, so the table assertion wasn't seen failing.
- `vue-tsc`, eslint and prettier are clean; 84 vitest tests under `Collections`, `RuleBuilder` and `Landing` pass.

## Not checked

- The selenium backend.
- `BuildFileSetWizard`, `DisplayCollectionAsSheet` and `FetchGrid` in a browser.

## Left out

- The numbered wizard steps still run off the right edge at 800 px. The issue lists this as phone only and leaves it for #25498, but it shows in an 800 px desktop window too.
- The other phone-only items in the issue.

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/issue_25617_sample_sheet_narrow_26_0/differential-review/snapshots/20261229T203456Z-implementation-5c93e0476f53.json
  implementation @ 5c93e0476f53 vs origin/release_26.0 (merge-base b602df5b5dcb)
  first snapshot: 2 commits, 10 files, 12 hunks
```
