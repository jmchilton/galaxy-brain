---
upstream_base_branch: release_26.2
related_records:
  - galaxy/branches/mapping_axes_model
  - galaxy/branches/subworkflow_mapping
---
# conditional_subworkflow_map_over_26_2

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:conditional_subworkflow_map_over_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/conditional_subworkflow_map_over_26_2)

## Status

Implemented and pushed: `5bdf40e77b6`, two commits on `release_26.2` `6724495c325`; not hardened or polished. [Debrief](implementation_debrief.md).

No PR.

Fork CI is green except macOS startup and the mulled unit tests, which got 503s from outside servers and are being rerun.

## Decisions

- John (2026-12-27): fix this on `release_26.2`, separately from the axes work. Ported from the first two commits of `mapping_axes_model`.
- After this merges forward to `dev`, `mapping_axes_model` drops its first two commits.
