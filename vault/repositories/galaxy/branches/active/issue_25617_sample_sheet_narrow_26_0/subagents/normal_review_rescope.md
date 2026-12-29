Run via Opus 5.6 (`claude-opus-5-6`) at high effort, on all seven commits at 79d213af9b1.

All four findings were acted on. Nothing was left out.

- The list wizard's last visible step is back at the right edge at normal widths. Instead of the suggested extra class, the wizard now renders only the steps that apply, so `:last-child` is right again. Measured in Galaxy at 1400 px: "Builder" ends at 1022, the row's right edge.
- The narrow test also requires source cards to be at least 160 px wide.
- Source cards no longer split across columns.
- A collection name shown on its own is centered and at most 400 px wide.

<details><summary>Review</summary>

The reviewer read the code and measured the wizard step, card and option CSS before and after in a standalone Chromium page, with Bootstrap's stylesheet and approximate text. It did not run Galaxy or the tests.

**1. Medium: the list wizard's steps move at normal widths.** `GenericWizard.vue:295-297`. `:last-child` still matched a `display: none` step. `ListWizard`'s last step (`rules`) is skipped unless the rules builder is chosen, so the visible "Builder" step took a share of the free space. The old grid put it at the right edge.

| Row width | Builder type | "Builder" starts, before | After |
| --- | --- | --- | --- |
| 758 px | `list` | 666 | 432 |
| 758 px | `list:paired` | 666 | 553 |
| 1058 px | `list` | 966 | 582 |

Only `ListWizard` is affected today. `BuildFileSetWizard` skips its last step only in `uploadModal` mode, which nothing passes, and the other five never skip theirs.

**2. Low-medium: the source card assertion does not cover the column change.** With `w-100` kept and `columns: 3 160px` removed, the cards are squeezed to about 74 px but still lie inside the step, so the test passes.

**3. Low: a source card can split across two columns** in windows of about 422 to 575 px. Bootstrap sets the three columns and the `inline-block` that keeps a card whole only from 576 px up, and the new rule applies at every width. With three cards, the middle one split at 500 and 570 px.

**4. Low, a design choice: in `model_objects` mode the collection name spans the whole form.** With the type and reference menus hidden, it was a centered third of the row.

Checked and sound:

- SCSS cherry-pick: the paste box gets its intended border color and corner radius. Its font size already came from `overrides.scss:72-77`. Drop highlights get a gray dashed border.
- Wizard steps with a visible last step match the old positions exactly at 758 and 1058 px. The progress line is 5 px shorter.
- Options under the table don't overlap from 263 to 1000 px, and stay on one row from 600 px up.
- Source cards at 743 and 1300 px are where they were.
- `minWidth` is in all four `defaultColDef`s. `RuleGrid` has its own sizing function and is unaffected.
- By reading, the test helpers work on both backends, and the step and options assertions fail without their changes.

</details>
