Follow-up to 🔀 #24123 and 🔀 #24260 - put stacked checkboxes, switches and radios in 24px rows, so they are easier to hit and meet WCAG 2.2's target-size rule.

![Tool form before and after: the same checkboxes, radios and switch, with slightly taller rows](screenshots/tool-form-check-radio-before-after.png)

In a stacked list at the default size, checkboxes, radios and switches are 16 to 18px tall and their centres are only 20.4px apart. At the small size they are 12 to 14px tall and 18px apart. That makes it easy to hit the wrong one, above all on a touch screen or with a tremor. [WCAG 2.2 AA](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html) asks for 24px targets, or 24px between the centres of smaller ones. The label is clickable too, but it was only as tall as the row.

These layouts failed axe's `target-size` rule. Each was rendered on its own in Chromium with mocked data, not in a running Galaxy:

| Failing controls | Before | After |
| --- | --- | --- |
| Export wizard include options | 3 | 0 |
| Tool form with checkboxes, radios and a switch | 8 | 0 |
| Sharing page | 2 | 0 |
| Workflow embed settings | 6 | 0 |
| Admin dialog for installing from the Tool Shed | 5 | 0 |
| Checkbox, switch and radio groups, wrapped, small and default sizes | 18 | 0 |
| Tool form drilldown, checkboxes | 11 | 6 |

***This fixes stacked rows, not every small control in Galaxy.*** The drilldown's remaining six failures are its three expand arrows and the inputs beside them. Those are too close side by side, which taller rows can't fix, and they failed before too.

***The controls themselves don't change size. Only the rows get taller: about 4px at the default size, 6px at small, nothing at large.***

***This deliberately moves away from the 20.4px rows that #24090 and #24123 kept to match Bootstrap.*** Matching made sense while swapping the components, and Bootstrap's rows were just as tight, so this isn't a regression from that work.

## What changed

- `GCheckbox` and `GRadio` get a 24px minimum height on their label, so lists that stack single controls by hand get it as well as the groups. The tool menu buttons and the multi-select already use the same minimum. Radios shown as buttons don't change.
- The taller label would have misaligned two rows whose text sits beside the control: the compact list filters, and the booleans with help text in the workflow run form. Both are re-aligned.

![Export wizard include options before and after](screenshots/export-include-options-before-after.png)

<details><summary>Why not a gap between the rows?</summary>

#24090 and #24123 set the gap between stacked rows to zero to match Bootstrap, and #24260 did the same for wrapped groups so that they read as one block. Those gaps stay at zero. Putting 0.25rem back would miss the lists built by hand from single checkboxes (export options, sharing, embed settings, install dialog), and at the small size would still leave rows 22px apart. With the height on the label, its full 24px is clickable, with no dead strip between rows.

#24260 also tightened the drilldown's radio rows from 23.1px to 20.8px and lined the arrow up with the radio. The arrow stays lined up, but the rows are now 24px, and the tree's connector lines sit about 1px lower against the inputs.

![Tool form drilldown before and after: taller rows, with the arrows still level with the radios](screenshots/drilldown-tree-radio-before-after.png)

</details>

<details><summary>What else moves</summary>

| Layout | Change in height |
| --- | --- |
| Tool form with 10 controls | +34px |
| Workflow embed settings | +22px |
| Admin dialog for installing from the Tool Shed | +19px |
| Export wizard include options | +11px |
| Sharing page | +7px |
| Rows of a selectable table, where no other cell is taller | +4px each |
| Rows of the tool form drilldown | +3px each |
| Header of the visualization lists | +8px |

Compact selectable tables fit about 10% fewer rows. Nothing moves sideways, and every control stays aligned with its own label. In table headers the checkbox now sits about 2px above the centre of the column titles.

![Workflow run form booleans after the change: the switch lines up with the first line of its help text](screenshots/workflow-run-form-boolean-realigned.png)

</details>

## Risks

Risks are minimal - this change doesn't lock Galaxy into particular difficult to change choices (a two-way door).

## Context

Builds on 🔀 #24090, 🔀 #24123 and 🔀 #24260, all part of 🎯 #23812. Needed by 🌿[vitest_story_foundation](https://github.com/jmchilton/galaxy/tree/vitest_story_foundation), whose browser tests run axe on the export wizard and fail without this change. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All nine items pass.</summary>

- [x] What does the user see when it fails? Nothing breaks: a browser without the CSS `lh` unit shows run form help about 2px higher than its switch.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? N/A. No tests added; happy-dom computes no layout, so a unit test could only repeat the CSS.
- [x] Are baseline tests in their own leading commits (if applicable)? N/A
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
- [x] Which existing workflows change behavior (if any)? None. Checkbox, radio and boolean inputs in the run form get slightly taller rows.
- [x] Who hits this in practice and what is the evidence? Anyone using stacked options, such as tool form lists or export settings; found with axe in Chromium, not from a user report.
- [x] Were simpler or existing approaches considered? If yes, describe which and why they weren't pursued. If no, why not? Yes. A gap in the export options leaves other stacks failing; one in the groups misses hand-written columns.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/stacked_checkbox_target_size/pr_checklist/). Run via claude-opus-5-6 at high effort.

</details>

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>Keep the fix in the shared components; no scope change.</summary>

Fixing only the export switches would leave tool forms and the other lists failing. Bigger controls would be a redesign. The drilldown's expand arrow is left for its own pull request. A 26.2 backport would mostly help radios in tool forms, so it can wait until someone asks.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/stacked_checkbox_target_size/scope_evaluation/). Run via claude-opus-5-6 at high effort.

</details>

### ✅ Second Frontier Model Review

<details><summary>No fault found in the rule; the compact list filters needed re-aligning.</summary>

The taller checkbox would have sat about 4px below its caption in the compact filters of the history and workflow lists. That row is now centred. It also noted that the run form switch would sit low beside its help text. That was left at first, then fixed once the screenshots showed it. Two comments were reworded.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/stacked_checkbox_target_size/codex_review/). Run via gpt-6.3-astra at high effort.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>None needed.</summary>

The change is one commit with 15 added lines.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/stacked_checkbox_target_size/baseline_refactor/).

</details>

## How to test the changes?
- [x] Instructions for manual testing are as follows:
  1. Open a tool or workflow form with a multiple-choice parameter shown as checkboxes, or the last step of **Export History to File**.
  2. One-line rows are 24px tall in the browser's inspector, and each control lines up with its text.
  3. Optionally, run the axe browser extension with WCAG 2.2 AA enabled: `target-size` no longer reports these controls.

<details><summary>Why there is no automated test here</summary>

Client unit tests run without layout, and axe leaves `target-size` off by default, so Galaxy's Selenium checks don't cover it. The browser stories on 🌿[vitest_story_foundation](https://github.com/jmchilton/galaxy/tree/vitest_story_foundation) do: its export wizard stories fail without this change. They cover default-size switches, not radios or the small size.

</details>

## License
- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
