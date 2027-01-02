---
related_records: galaxy/branches/workbook_header_words_26_2
---
# Import sheets read columns such as `Urine` or `Genotype` as links, file types or genomes

From 25.1 to `dev`, a header only has to begin or end like a name that Galaxy knows. Lab columns then stop an import, set a wrong genome build, or replace a sample's link. **Recommendation:** post ([proposal](proposal.md), [labels](issue_tags.md), [debrief](debrief.md), [spellings to keep](header_spellings.md)).

Work in the same files, not fixing it: [`import_checksum_columns_25_1`](../../../branches/active/import_checksum_columns_25_1/index.md), which a fix for 25.1 to 26.1 has to build on, and [`sample_sheet_unique_identifiers_25_1`](../../../branches/active/sample_sheet_unique_identifiers_25_1/index.md), which already handles name columns in sample sheets.
