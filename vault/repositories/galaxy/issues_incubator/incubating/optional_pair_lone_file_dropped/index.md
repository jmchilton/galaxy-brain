---
related_records:
  - galaxy/branches/rule_builder_empty_identifiers_25_1
  - galaxy/branches/optional_pair_lone_files_25_1
---
# Rule builder drops files without a partner when "Optional Paired-end Indicator" is used

On 25.1 to `dev`, a sample with only a forward or only a reverse file is imported as an empty element with no message, and a `list:paired_or_unpaired` can't be built from history datasets at all. **Recommendation:** post ([proposal](proposal.md), [labels](issue_tags.md), [debrief](debrief.md)).
