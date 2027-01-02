---
related_records: galaxy/branches/sample_sheet_table_headers_26_2
---
# Sample sheet tables with a missing or different header lose or swap values without a message

From 25.1 to `dev`, an uploaded table with its columns in another order is stored with the conditions and batches swapped. Without a header line, the first sample (uploaded) or all values (pasted) are lost. **Recommendation:** post ([proposal](proposal.md), [labels](issue_tags.md), [debrief](debrief.md)).

Work in the same files, not fixing it: [`workbook_header_words_26_2`](../../../branches/active/workbook_header_words_26_2/index.md), [`sample_sheet_unique_identifiers_25_1`](../../../branches/active/sample_sheet_unique_identifiers_25_1/index.md) and [`fetch_import_failures_26_2`](../../../branches/active/fetch_import_failures_26_2/index.md).
