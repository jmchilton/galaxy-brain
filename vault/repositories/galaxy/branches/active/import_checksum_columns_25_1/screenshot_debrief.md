# Screenshot debrief

Screenshots successfully obtained, at `e74afd2f9d8` with a freshly built client. They come from `test_rules_workbook_with_sha256_column`, which passed with Selenium. I ran and checked them myself, without a subagent.

| Screenshot | Shows |
| --- | --- |
| `screenshots/rules_workbook_sha256_column.png` | The rule builder after the upload of a workbook: "Set column A as Hash (SHA256)", and the checksums in the table |
| `screenshots/rules_workbook_sha256_column_imported.png` | The history after the import: the file with the right checksum is green, the one with the wrong checksum is red |

**Without a screenshot:** the second checksum and tag columns of the sample sheet grid, and the message that refuses one checksum for two links. Unit tests cover both. The two browser tests that open the grid have no such columns. They pass on this client, and their screenshots look normal, so they weren't kept.
