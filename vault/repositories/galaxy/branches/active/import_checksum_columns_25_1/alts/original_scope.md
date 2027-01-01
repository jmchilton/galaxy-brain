# Alternative: original scope

Branch [`import_checksum_columns_25_1_alt_original_scope`](https://github.com/jmchilton/galaxy/tree/import_checksum_columns_25_1_alt_original_scope), head `16583e41e08`, 6 commits.

It has only what the [prepared issue](../../../../issues_incubator/incubating/rule_builder_sha_checksum_columns/proposal.md) proposes: the SHA names, blank cells, the second checksum column of a paired sample sheet, and the refusal of one checksum for two files.

Two cases go wrong there that the branch fixes:

- **Unknown columns shift the cells after them.** With `URI,Notes,MD5`, the note is used as the checksum. If the note is empty, the file isn't checked and nothing says so.
- **Checksums in capitals fail** for the right file.
