Run via gpt-6-sol at medium effort.

# Codex review

One finding at `0e1c9a166f8`, not acted on.

- **Clicking "Learn more" on an export card no longer selects that format:** true, and intended. Opening a help link shouldn't change the choice, and `GCard` ignores clicks on links and buttons in the same way. Easy to restore if John prefers the old behavior.

<details>
<summary>Full review</summary>

**P2, correctness, `client/src/components/Common/SelectableCard.vue:44`: Clicking an export card's Learn more link no longer selects that format** (confidence: certain)

The previous export format card selected its plugin for any click inside the card. The new shared click handler excludes anchors, so following the existing Learn more link no longer updates the selected format. This changes the specified mouse behavior.

Failure scenario: With the compressed format selected, click Learn more on the RO-Crate card. The link opens, but the RO-Crate format remains unselected; previously the same click selected it.

</details>
