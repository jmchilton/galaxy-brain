---
related_records:
  - galaxy/branches/sample_sheet_empty_optional_cells_26_2
  - galaxy/branches/fetch_import_failures_26_2
---
# A wrong value in a sample sheet fails the import only after the downloads, without saying which value

From 25.1 to `dev`, the sheet doesn't check the validators of its columns, or values that come from a table. The import fails at the end with "Unknown error", and the typed values are gone. **Recommendation:** post ([proposal](proposal.md), [labels](issue_tags.md), [debrief](debrief.md)).

Cells that nobody filled in and that are stored as empty text, 0 or "no" are a second issue, described in the [debrief](debrief.md#k2-cells-that-nobody-filled-in).
