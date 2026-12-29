Run via claude-opus-5-6 at high effort.

**Recommendation: no scope change. Ship the shared-label fix as implemented, as a dev PR.** The branch has already made the expansion worth making, from three export switches to every stacked checkbox, switch and radio. What else I found is separate work: a story for the groups in the foundation branch, the drilldown caret, and a possible 26.2 backport.

One thing to do here without widening the change: tell reviewers that it reverses a recent choice. Three October commits kept these rows at BootstrapVue's height on purpose (`cdc3ed5064f`, `cf771b5285d`, `6ce235b8ae3`), and [#24260](https://github.com/galaxyproject/galaxy/pull/24260) describes wrapped groups reading "as one block". The description should say that rows grow by about 4 px, and why.

Evaluated `7a37cb6d63d..c01bb09f578`: the original commit plus the fixup from the Codex review, which centres the compact filter's caption. I read code only. Pixel values marked "calculated" come from the CSS; the axe results are the coordinator's.

## Scopes considered

| Scope | Verdict |
| --- | --- |
| [As implemented](#as-implemented) | **Recommended** |
| [Only the export switches](#only-the-export-switches) | No |
| [Row gaps in the groups and columns](#row-gaps-in-the-groups-and-columns) | No |
| [Only labelled controls](#only-labelled-controls) | No, unless the renderings show tables that grew too much |
| [Bigger inputs or hit area](#bigger-inputs-or-hit-area) | No |
| [Drilldown caret](#drilldown-caret) | Good follow-up, its own PR |
| [Other small controls](#other-small-controls) | Follow-up, after measuring |
| [Story for the groups](#story-for-the-groups) | Good follow-up, in the foundation branch |
| [Selenium axe check](#selenium-axe-check) | No |
| [Target release_26.2](#target-release_262) | Dev PR first; backport if John wants it |

### As implemented

`min-height: 24px` on the label of `GCheckbox` and of `GRadio` outside button mode, plus centring in `FilterMenuBoolean`.

| Pros | Cons |
| --- | --- |
| <ul><li>Covers the groups, hand-written columns and later callers with one rule per component</li><li>The label is clickable, so a labelled row is itself a 24 px high target. A gap would only add dead space</li><li>The inputs keep their size</li><li>The client already sets 24 px minimums this way, for example in `ClickToEdit` and `ToolOptionsButton`</li></ul> | <ul><li>Changes row height wherever the components are used, about 65 files, including places that did not fail</li><li>Table rows can grow where the checkbox is the tallest cell</li><li>Has no automated test of its own</li></ul> |

### Only the export switches

`flex-gapy-1` on the column in `ExportIncludeOptions.vue`, as the foundation's scope evaluation first proposed.

| Pros | Cons |
| --- | --- |
| <ul><li>One class, visible in one place</li><li>Enough for the foundation to drop its three exceptions</li></ul> | <ul><li>Leaves the other failing layouts, including multi-selects and radios in tool forms</li><li>Each new stack has to remember the gap</li></ul> |

### Row gaps in the groups and columns

A row gap in `GCheckboxGroup` and `GRadioGroup`, plus one in each hand-written column.

| Pros | Cons |
| --- | --- |
| <ul><li>Leaves single controls and tables alone</li></ul> | <ul><li>Puts back the gap that the October commits removed</li><li>0.25rem is not enough for `small`: 18 + 4 = 22 px (calculated)</li><li>Has to be repeated in export, sharing, page embed, Tool Shed install and any later column</li></ul> |

### Only labelled controls

Apply the minimum only when the control has a visible label, leaving table and card checkboxes as they were.

| Pros | Cons |
| --- | --- |
| <ul><li>No growth in tables, whose cell padding already keeps rows more than 24 px apart</li><li>The `FilterMenuBoolean` fixup would not be needed</li></ul> | <ul><li>Row height would depend on whether a label is passed, which is easy to miss</li><li>An unlabelled stack, or one labelled from outside, would still fail</li></ul> |

<details>
<summary>Where tables can grow (calculated)</summary>

- `GTable` selection cells: about 4 px, only in rows where no other cell is taller.
- `GridList`: up to 8 px, because `m-2` adds 16 px around the box (32 px before, 40 px after). Only the visualization lists use batch selection there.

If the renderings show this matters, fix the margin in `GridList` and keep the shared rule simple.

</details>

### Bigger inputs or hit area

Make the inputs 24 px, or extend their clickable area with padding or a pseudo-element.

| Pros | Cons |
| --- | --- |
| <ul><li>Meets the size requirement without relying on spacing</li><li>Would help unlabelled checkboxes most</li></ul> | <ul><li>24 px inputs are a redesign: they are 12 to 22 px now, and would no longer match the text or other controls</li><li>For labelled controls the label already is the larger hit area</li><li>An extended area on an unlabelled checkbox can take clicks meant for the row around it</li></ul> |

### Drilldown caret

In `FormDrilldownOption.vue`, the expand caret is an 18 px wide button directly beside the checkbox or radio.

| Pros | Cons |
| --- | --- |
| <ul><li>Likely still fails the same rule: the centres are about 17 to 21 px apart horizontally (calculated), which a minimum height can't change</li><li>Same tool forms as the lists fixed here</li><li>The caret also has no accessible name and no expanded state</li></ul> | <ul><li>Widening it moves the tree's indentation, a separate visual decision</li><li>A complete fix adds the name and state, with tests, in a component this branch doesn't touch</li><li>Not yet measured</li></ul> |

This is the closest call. It is a good next bug fix, but it shares no code with this one. Until then, the PR should claim "stacked rows" and not every checkbox layout.

### Other small controls

No clear failure turned up elsewhere in the galaxy-ui package.

| Pros | Cons |
| --- | --- |
| <ul><li>One accessibility pass over the package</li></ul> | <ul><li>`GTip`'s arrows are small, but the counter between them keeps them far enough apart</li><li>Clickable `GBadge` (about 20 px high) and inline icon-only `GButton` are candidates only where they sit close together, so each layout needs measuring</li></ul> |

Outside the package, `RuleCollectionBuilder.vue` still has native checkboxes and radios. Moving those to the shared components is a refactoring of its own.

### Story for the groups

A `GRadioGroup` and `GCheckboxGroup` story in `client/src/components/BaseComponents/` on the foundation branch: stacked, wrapped and `small`.

| Pros | Cons |
| --- | --- |
| <ul><li>The wizard plays would catch a regression only for default-size switches. Nothing would catch one in `GRadio`, in wrapped groups or at `small`</li><li>Stories run axe in CI without a play, so this is one short file</li><li>The coordinator's throwaway stories already cover these layouts</li></ul> | <ul><li>Adds a third example to the foundation</li><li>This branch merges without a test, so its PR has to rely on the measurements and manual steps</li></ul> |

It can't go here, because Storybook doesn't exist on dev. If John wants the foundation kept as it is, the story fits the first batch after it. A unit test that searches the CSS for `24px` would only repeat the code.

### Selenium axe check

Assert `target-size` in an end-to-end test, for example on a tool form.

| Pros | Cons |
| --- | --- |
| <ul><li>Tests the real page</li><li>Would not depend on the foundation</li></ul> | <ul><li>The rule is off by default in axe, both in Selenium's 4.7.1 and in the current 4.14.1, and `axe_eval` passes no options. An assertion today would pass without checking anything</li><li>Enabling it means changing the Selenium and Playwright drivers and the shared interface</li><li>The baseline check only looks at `critical` violations; this rule is `serious`</li></ul> |

### Target release_26.2

Galaxy's policy is the oldest supported branch that has the bug. That is 26.2 for `GRadio` in tool forms; 26.1 has neither radio component.

| Option | Pros | Cons |
| --- | --- | --- |
| **Dev PR** (recommended) | <ul><li>Every layout measured as failing uses these components on dev</li><li>The foundation can stack on it now</li></ul> | <ul><li>26.2 ships with the radio problem unless it is backported</li></ul> |
| **Dev PR, then a backport** | <ul><li>Fixes tool-form radios in 26.2</li><li>Has a recent precedent: [#25340](https://github.com/galaxyproject/galaxy/pull/25340) backported a dev fix during 26.2 testing</li></ul> | <ul><li>`GRadio` conflicts in one hunk; `GCheckbox` applies cleanly</li><li>The merge forward may conflict there too</li></ul> |
| **Release PR, merged forward** | <ul><li>Follows the policy to the letter</li></ul> | <ul><li>The foundation waits for the merge forward, or carries a copy</li><li>The `FilterMenuBoolean` part still needs dev, where that filter uses `GCheckbox`</li></ul> |

<details>
<summary>What a 26.2 fix would cover</summary>

On `release_26.2` the tool-form multi-select, export options, sharing page and workflow embed settings still use Bootstrap's checkboxes, and the October commits say that the shared groups copied Bootstrap's row height. Those lists therefore probably have the same problem, and this change would not fix them. The other `GCheckbox` uses there are in spaced rows or tables. In practice a backport fixes one control, `FormRadio.vue`.

26.2 has no release tag yet, and accessibility fixes have gone into it before ([#24046](https://github.com/galaxyproject/galaxy/pull/24046)), so nothing rules a backport out. It is just a small gain.

</details>

## Questions for John

1. Is a dev PR right, and do you want a 26.2 backport for the tool-form radios? I would open the dev PR and backport only if a reviewer asks.
2. Should the foundation branch get the short story for the checkbox and radio groups? I would add it, because the wizard plays don't cover radios.
3. Should the drilldown caret become its own bug-fix branch?
