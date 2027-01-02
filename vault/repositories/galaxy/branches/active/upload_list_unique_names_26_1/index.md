---
upstream_base_branch: release_26.1
related_records: galaxy/issues_incubator/sample_sheet_repeated_identifiers
---
# Files with the same name all end up in the list

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.1...jmchilton:galaxy:upload_list_unique_names_26_1?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/upload_list_unique_names_26_1)
- [Prepared issue](../../../issues_incubator/incubating/sample_sheet_repeated_identifiers/index.md) (not filed). This branch fixes the part about the upload form.

## Status

- **Branch:** implemented and hardened, head `8daf3d6e5ae`. See the [debrief](implementation_debrief.md), which has the questions for John.
- **PR:** none; the issue isn't filed.
- **CI:** queued on 2027-01-02, no result yet.

## Base

`release_26.1` at `95e65deeee1`: the oldest release with this form, where it is a beta. In 26.2 it is the only upload form. The branch takes PRs.
