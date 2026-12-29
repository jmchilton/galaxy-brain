Screenshots successfully obtained.

Six before/after pairs in `screenshots/` (not committed). "Before" is the client source of the base, `fb9c5c3aa8f`; "after" is `1792f2ea0ec`. Both show the same test user, history, page and library.

| Pair | What it shows |
| --- | --- |
| `history_items_{before,after}.png` | While selecting: the edit and delete icons sit slightly further apart, and each row is a few pixels taller. One item is expanded, one selected. |
| `delete_collection_menu_{before,after}.png` | The delete button of a collection is one larger button with one focus ring, not a menu button inside another button. The two menu choices are unchanged. |
| `history_card_focus_{before,after}.png` | The focused card (top right) has a blue border instead of a grey one. The ages of the histories differ because the captures were minutes apart. |
| `tool_section_actions_{before,after}.png` | The "Show full section" filter icon moved from beside the section name to the right edge. The hover background now ends before the icon. |
| `page_diff_{before,after}.png` | Added lines are a darker green and unchanged lines a darker grey. The difference is small. |
| `library_description_{before,after}.png` | The link in the description is underlined. |

## How they were made

With a throwaway Playwright script rather than the E2E screenshots, because a pair needs the same data and crop on both versions. The card was focused from the script, not with the Tab key.

## Left out

- Red buttons: the text goes from very pale red to white, which is hard to see in an image. Not captured.
- Other small icon buttons: not captured; the collection's delete button shows the 24px size.
