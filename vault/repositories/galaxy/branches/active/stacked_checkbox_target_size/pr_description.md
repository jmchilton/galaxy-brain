Follow-up to 🔀 #24260 - give stacked checkboxes, switches and radios the 24px of space that accessibility rules ask for.

![Tool form before and after: the same checkboxes, radios and switch, with slightly taller rows](screenshots/tool-form-check-radio-before-after.png)

In a stacked list, each checkbox, switch or radio is 12 to 18px tall and its neighbour's centre is only 20.4px away (18px at the small size). That makes it easy to hit the wrong one, above all on a touch screen or with a tremor. [WCAG 2.2 AA](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html) allows controls this small only when their centres are at least 24px apart.

Every plain stack I measured in Chromium failed axe's `target-size` rule, and all of them pass now:

| Failing controls | Before | After |
| --- | --- | --- |
| Export wizard include options | 3 | 0 |
| Tool form with checkboxes, radios and a switch | 8 | 0 |
| Sharing page | 2 | 0 |
| Workflow embed settings | 6 | 0 |
| Tool Shed install dialog | 5 | 0 |
| Checkbox and radio groups, wrapped over several lines | 18 | 0 |
| Tool form drilldown, checkboxes | 11 | 6 |

The drilldown's remaining six are its expand arrows and the inputs right beside them. That is a horizontal gap this change can't fix, and it fails today too.

***The controls themselves don't change size. Only the rows get taller, by about 4px (6px at the small size).***

## What changed

- `GCheckbox` and `GRadio` get a 24px minimum height on their label, so every list that uses them is fixed, in Galaxy and the Tool Shed. Radios shown as buttons don't change.
- Two places put text beside the control instead of in its label, so they are re-aligned to the taller row: the compact list filters and the booleans in the workflow run form.

![Export wizard include options before and after](screenshots/export-include-options-before-after.png)

<details><summary>Why not a gap between the rows?</summary>

***This does undo part of a deliberate choice.*** The switch from BootstrapVue removed row gaps from these groups to keep Bootstrap's 20px rows. #24260 also tuned the drilldown so that its arrow lines up with the radio; that alignment still holds (0.02px off before, 0px now).

A 0.25rem gap in the groups would miss the lists built by hand from single checkboxes (export options, sharing, embed settings, install dialog), and at the small size it still leaves rows 22px apart. With the height on the label, the whole 24px row is also clickable.

</details>

<details><summary>What else moves</summary>

| Layout | Change in height |
| --- | --- |
| Tool form with 10 controls | +34px |
| Workflow embed settings | +22px |
| Tool Shed install dialog | +19px |
| Export wizard include options | +11px |
| Sharing page | +7px |
| Rows of a selectable table | +4px each |
| Header of the grid lists | +8px |

Compact selectable tables fit about 10% fewer rows. Nothing moves sideways, and every control stays aligned with its own label.

![Grid list before and after](screenshots/grid-list-before-after.png)

![Workflow run form booleans after the change: the switch lines up with the first line of its help text](screenshots/workflow-run-form-boolean-realigned.png)

</details>

## Risks

Risks are minimal - this change doesn't lock Galaxy into particular difficult to change choices (a two-way door).

## Context

Builds on 🔀 #24260 and the move from BootstrapVue checkboxes and radios to Galaxy's own (#23812). Part of 🌿[vitest_story_foundation](https://github.com/jmchilton/galaxy/tree/vitest_story_foundation), whose browser tests run axe on the export wizard and fail without this change. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

@@CHECKLIST@@

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>Keep the fix in the shared components; no scope change.</summary>

Fixing only the export switches would leave tool forms and the other lists failing. Bigger controls would be a redesign. The drilldown's expand arrow is left for its own pull request. A 26.2 backport would mostly help radios in tool forms, so it can wait until someone asks.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/stacked_checkbox_target_size/scope_evaluation/). Run via claude-opus-5-6 at high effort.

</details>

### ✅ Second Frontier Model Review

<details><summary>No fault found in the rule; the compact list filters needed re-aligning.</summary>

The taller checkbox would have sat about 4px below its caption in the compact filters of the history and workflow lists. That row is now centred. Two comments were also reworded.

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
  2. The rows are 24px tall in the browser's inspector, and each control lines up with its text.
  3. Optionally, run the axe browser extension with WCAG 2.2 AA enabled: `target-size` no longer reports these controls.

<details><summary>Why there is no automated test here</summary>

Client unit tests run without layout, so they can't measure this. Selenium's accessibility checks use axe's defaults, which leave `target-size` off.

</details>

## License
- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
