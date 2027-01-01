Run via gpt-6.2-sol at high effort.

# Codex review

Codex made six findings about `05f1c7f0e5f`. All are true, and none is fixed in this step. Five are bugs that 25.1 has anyway. The fifth in the table comes from this branch and goes to the scope evaluation.

Codex's command sandbox doesn't start on this machine, so it got the diff and the files as input. It ran nothing.

| # | Finding | On the base too | What happened |
| --- | --- | --- | --- |
| 1 | A CSV with a header and one short row isn't read, because the delimiter can't be detected. | Yes | **Left.** 26.2 detects it in another way (`9fdae29bc0a`, `a2428f1608e`). |
| 2 | Instructions that a generated workbook leaves in a blank checksum cell are sent as the checksum. So is a typing error. | Yes | **Left** for the scope evaluation. The file fails its check, and the message names the wrong text. |
| 3 | An empty optional second link still makes a reverse file, with the link `http://`. | Yes | **Left.** `rule_builder_empty_identifiers_25_1` handles empty links. |
| 4 | In Excel, an empty heading hides all columns to its right, such as an `MD5` column after a spacer. | Yes | **Left** for the scope evaluation. |
| 5 | A second `Genome` or `Tag` column of a sample sheet can be edited, but only the first is used. | No: both columns showed and edited the first one's cells | **Left** for the scope evaluation. |
| 6 | A blank line in a text sample sheet raises an `IndexError`. | Yes | **Left.** Fixed in 26.2. |
