---
upstream_base_branch: release_25.1
related_records:
  - galaxy/issues_incubator/sample_sheet_repeated_identifiers
  - galaxy/issues_incubator/auto_build_list_pairs_numbered_files
---
# Every row of a sample sheet gets its own identifier

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_25.1...jmchilton:galaxy:sample_sheet_unique_identifiers_25_1?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/sample_sheet_unique_identifiers_25_1)
- [Prepared issue](../../../issues_incubator/incubating/sample_sheet_repeated_identifiers/index.md) (not filed)

## Status

- **Branch:** works, pushed at `449660d027a`, 14 commits, hardened three times. **Waiting for one decision by John:** should an uploaded sheet get names for the rows that have none? My recommendation is to merge without that. See the [implementation debrief](implementation_debrief.md), which also has four smaller questions.
- **PR:** none; the issue isn't filed.
- **CI:** started on John's fork on 2027-01-01, not finished.

## Alternatives

- [Original scope](alts/original_scope.md): automatic pairing can still join files of different samples.
- [First expansion](alts/similar_names.md): files are still paired if their names are 99% the same.

## Base

`release_25.1` at `41ee2dc2dd0`: the oldest release with the bug. Samples are lost without a message, the fix is small and only in the client, and the branch still takes PRs, although its 12 months of security support ended in December.

## Not in this branch

- **Upload into a list** loses files with the same name too. That form first appears in 26.1, so it needs its own branch on `release_26.1`. It gets its own row in the findings triage, and can share the numbering in `sheet/identifiers.ts` once this branch has merged forward.
- **A check in `POST /api/tools/fetch`:** John's decision. My recommendation is to refuse repeated names there on `dev`, as a separate PR.
