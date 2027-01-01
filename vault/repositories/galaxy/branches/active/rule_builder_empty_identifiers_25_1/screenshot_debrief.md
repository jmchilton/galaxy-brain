# Screenshot debrief

Screenshots successfully obtained, from the Selenium run of `test_rules_rows_without_identifier` at `9b8757e0440`. No tweaks were needed.

| Screenshot, in `screenshots/` | What it shows |
| --- | --- |
| `rules_rows_without_identifier_1_message.png` | The message above the table names column B and row 2 with its link. **Upload** is disabled. |
| `rules_rows_without_identifier_2_filter_edit.png` | The filter for empty cells, set to column B. The message stays until it's applied. |
| `rules_rows_without_identifier_3_filtered.png` | The row is gone, and so is the message. **Upload** is enabled. |
| `rules_rows_without_identifier_4_imported.png` | The history with the list of the two other samples. |

The note "Rows contain differing numbers of columns" in the first and third picture is older than the branch. It stays after the row is filtered out.

There are no pictures of the other new messages: a missing collection name or link, a rule on a column that doesn't exist. They look the same as the first one, or like any failed rule.
