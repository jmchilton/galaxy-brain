---
upstream_base_branch: dev
parent_branch: issue_25451_runtime_output_filters
related_records:
  - galaxy/issues/25451
---
# Decide output filters on a connected dataset's ext from the upstream output's declared format (#25451 add-on A)

- [Open PR](https://github.com/jmchilton/galaxy/compare/issue_25451_runtime_output_filters...issue_25451_declared_ext_filters?expand=1) (against the parent on the fork; the parent isn't upstream yet)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/issue_25451_declared_ext_filters)

## Status

Implemented 2026-12-17 at `0dbf41feebb` on the parent's pre-rewrite head `df8c93e6472` (same tree as `8005a78deef`); [debrief](initial_implementation_debrief.md). Reviewed; review fixes at `7c48f449c26` ([review](subagents/normal_review_1.md)). Rebased 2026-12-17 onto the re-scoped parent at `a54ca1db46b`; head `75696b0eb2a` (see the debrief's rebase section).

No PR.

No CI yet.

## Decisions

- Optional add-on to the base, requested by John (via the gx-issues-af session). Comparison with the base and add-on B: [addons](../issue_25451_runtime_output_filters/addons.md).
- A filter reading a connected dataset's `ext` is decided now when the upstream output's format is fixed: not `format_source`, not a multi-format `data` input, not a mixed list. Reference case: dada2 `removeBimeraDenovo` (IWC `dada2_paired`).
