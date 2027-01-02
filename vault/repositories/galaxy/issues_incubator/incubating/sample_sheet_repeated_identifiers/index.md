---
related_records:
  - galaxy/branches/sample_sheet_unique_identifiers_25_1
  - galaxy/branches/upload_list_unique_names_26_1
---
# Importing samples with the same identifier keeps only one of them, and Galaxy says it worked

From 25.1 to `dev`, a sample sheet loses samples whose links end in the same file name, and pairs can get the values of one sample with the files of another. Uploading straight into a list loses files too. **Recommendation:** post ([proposal](proposal.md), [labels](issue_tags.md), [debrief](debrief.md)).

Related, but not fixing it: [`fetch_import_failures_26_2`](../../../branches/active/fetch_import_failures_26_2/index.md) and [`rule_builder_empty_identifiers_25_1`](../../../branches/active/rule_builder_empty_identifiers_25_1/index.md).
