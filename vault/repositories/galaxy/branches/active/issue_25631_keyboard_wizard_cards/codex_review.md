Run via gpt-6-sol at medium effort.

# Codex review

One finding on the expanded branch at `6a252f3946a`, about reuse and with no failure behind it. Not acted on.

- **`SelectableCard` repeats the overlay button of `GCard`:** true, but `GCard` has no selected state and a different header and layout, and using it would redraw the wizards' cards. What repeats is about ten lines of CSS. `GTable`'s row button is a third copy of that, but it is in the shared UI package, which can't use the client's styles.

After this review the code changed again in small ways, listed in `thermo_nuclear_review.md`. Codex hasn't seen those.

<details>
<summary>Full review</summary>

**P3, reuse, `client/src/components/Common/SelectableCard.vue:28`: SelectableCard duplicates GCard's clickable card behavior** (confidence: certain)

GCard.vue already provides a focusable button beside card content, mouse click handling, and Enter/Space activation. SelectableCard reimplements that interaction and its overlay styling instead of extending or using the existing card abstraction.

Failure scenario: No current user-visible failure was established. The concrete duplication means a correction to clickable card behavior in GCard will not reach these wizard cards unless it is repeated here.

</details>
