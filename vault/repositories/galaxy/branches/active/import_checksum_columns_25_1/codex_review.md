Run via gpt-6.2-sol at high effort.

# Codex review

Codex made eight findings about `8d7cfe9c09e`. Nothing was changed for them. Only the sixth is a case that `release_25.1` reads and the branch doesn't, and it takes an unusual sheet.

Codex's command sandbox doesn't start on this machine, so it got the diff and the files as input. It ran nothing.

| # | Finding | On the base too | What happened |
| --- | --- | --- | --- |
| 1 | Library uploads can lose letters of a name that ends in `.gz` or `.zip`. | Yes | **Not ours.** Fixed in `release_25.1` by #25506, after this branch started. |
| 2 | Instructions that a generated workbook leaves in a blank checksum cell are sent as the checksum. | Yes | **Left**, as in the last scope evaluation. |
| 3 | A CSV with a header and one short row isn't read. | Yes | **Left.** |
| 4 | An empty optional second link still makes a reverse file. | Yes | **Left.** `rule_builder_empty_identifiers_25_1` handles empty links. |
| 5 | In Excel, an empty heading hides the columns to its right. | Yes | **Left**, as in the last scope evaluation. |
| 6 | A quoted cell with a comma and a line break, in the first rows, can end the sample inside the quotes. | No | **Left.** True for one row with over 1,000 characters in such a cell. 2,000 made-up sheets with shorter notes of this kind were all read, as on 25.1. The code is 26.2's. |
| 7 | A blank line in a text sample sheet raises an `IndexError`. | Yes | **Left.** Fixed in 26.2. |
| 8 | A second `Genome`, `Type`, `Name` or `Info` column of a sample sheet can be edited, but only the first is used. | No: both columns showed and edited the first one's cells | **Left**, as in the last scope evaluation. A file can have only one of each. |
