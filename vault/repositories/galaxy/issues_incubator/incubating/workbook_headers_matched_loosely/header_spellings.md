# Header spellings that must keep working

Found on `dev` (`f7bed96c7b2`) on 2027-01-01. [`compare_rules.py`](compare_rules.py) has them as a list and checks a rule against them.

| Source | Spellings |
| --- | --- |
| Generated templates (`_request_to_columns`) | `URI`, `URI 1 (Forward)`, `URI 2 (Reverse)`, `URI 2 (Optional/Reverse)`, `Name`, `List Identifier`, `Outer List Identifier`, `Inner List Identifier`, `Collection Name` |
| Help sheet of the templates (`example_column_names` in `rule_targets.yml`) | `Name`, `DBKey`, `DB Key`, `Genome`, `Genome Build`, `Info`, `File Type`, `file extension`, `Extension`, `Tag`, `Group Tag`, `grouptag`, `Name Tag`, `nametag`, `MD5`, `MD5 hash`, `MD5-Sum`, and for SHA1, SHA256 and SHA512: `SHA1`, `sha-1 hash`, `SHA1-Sum` |
| Labels in the rule builder (`columnHeader` or `label` in `rule_targets.yml`) | also `General Purpose Tag`, `URL`, `Deferred URL`, `Hash (MD5)` and the same for the other checksums |
| `rule_target_column_specification.yml` (server and client tests) | also `List Name`, `url deferred`, `deferred url`, `build`, `Type`, `Paired Identifier`, `MD5Sum`, `Hash MD5`, `SHA-1 Sum`, `Hash SHA-1` |
| Unit tests (`test_fetch_workbooks.py`, `test_sample_sheet_workbook.py`) and their workbooks | also `URI 1`, `URI 2 (Optional)`, `URI 3`, `List Identifier 1`, `Paired Identifier (Optional)`, `MD5 Sum 1 (Forward)`, `MD5 - Sum - 1 `, `MD5 Sum - 2`, `SHA-512 - 1`. The sample sheet tests add `genome` and `dbkey` |
| Browser tests (`test-data/rules/workbook_example_*.tsv`) | `name`, `url`, `genome`, `LIST IDENTIFIER`, `TYPE`, `forward_url`, `reverse_url` |
| [Example sheets](https://github.com/jmchilton/galaxy-examples) of #20288 | `Name`, `URI`, `Info`, `List Identifier`, `URI 1`, `URI 2` |
| Field guide `workbook-import` | `File type`, and it tells readers to rename `Strain name`, `Genotype`, `Genome size` and `Urine` |
| Galaxy Training Network (`main`, 2026-12-30) | none. Its rule builder tutorials set the columns by hand |

**Also read today, but not written down anywhere:** `Sample name`, `Dataset name`, `Data type`, `Reference genome`, `Genome assembly`, `FASTQ URL`, `Download URL`, `R1 URL`, `MD5 checksum`, `Checksum (MD5)`, `Group tags`. Real sheets may use them.

**Not read, although Galaxy uses them as labels:** `Paired Indicator` and `Optional Paired Indicator`, each a `columnHeader` in `rule_targets.yml`. A case in the specification is described as "paired indicator", but tests `Paired Identifier`.

**Read by position, so the rule doesn't matter:** the template's own columns in a sample sheet, such as `URI 1 (forward if paired)` and `Element identifier`, and the workflow's columns.
