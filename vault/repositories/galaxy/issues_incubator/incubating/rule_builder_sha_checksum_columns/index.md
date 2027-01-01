---
related_records: galaxy/branches/import_checksum_columns_25_1
---
# Checksum columns in an import sheet are refused, ignored or used for the wrong file

On 25.1 to `dev`, SHA1 and SHA256 columns stop a rule-based import with a JavaScript error, SHA512 columns are ignored, and the second checksum column of a paired sample sheet isn't used. **Recommendation:** post ([proposal](proposal.md), [labels](issue_tags.md), [debrief](debrief.md)).
