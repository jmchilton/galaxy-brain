---
related_records:
  - galaxy/branches/upload_mismatched_pairs_26_2
  - galaxy/branches/upload_list_unique_names_26_1
  - galaxy/issues_incubator/paired_list_identifier_only_extension
  - galaxy/issues_incubator/auto_build_list_pairs_numbered_files
---
# The upload form pairs files by their order, without a warning

From 26.0 to `dev`, files that aren't in order are paired across samples, or with forward and reverse swapped. The list looks right, and the file names are gone. **Recommendation:** post ([proposal](proposal.md), [labels](issue_tags.md), [debrief](debrief.md)), and build the fix on `upload_list_unique_names_26_1`.
