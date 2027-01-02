Run via Claude Opus 5.6.

# Screenshot debrief

Screenshots successfully obtained, with Playwright on a built client at `6eea1ee688d`. They are in `screenshots/`, which Git ignores.

| Screenshot | Test | What it shows |
| --- | --- | --- |
| `workflow_extract_deleted_input_same_name.png` | `test_extract_input_named_like_deleted_dataset` | **The form as it opens.** The deleted Table isn't checked, and the other one is called `Table`. Before, it was `Table (2)`. |
| `workflow_extract_deleted_input_checked.png` | the same | **The deleted Table is checked too.** It is the one that becomes `Table (2)`. |
| `workflow_extract_starred_outputs_same_name.png` | `test_extract_starred_outputs_with_same_name` | **Outputs of two runs of a tool, both starred.** |

`deleted_input_same_name_cards.png` is the first one, cut down to the cards. The PR description uses it.

## Could be better

- **The number of a starred output can be out of view.** The card cuts a long label off ("Concatenate multiple datase…"), so the ` (2)` can't be seen in the third picture. The test checks it in the saved workflow. The card did this before, and the full label is in the rename window.

No picture shows the message after a rename that adds a number. A Vitest test covers it.
