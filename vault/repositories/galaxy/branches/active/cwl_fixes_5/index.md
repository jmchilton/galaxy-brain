---
upstream_base_branch: dev
related_records:
  - galaxy/branches/subworkflow_mapping
---
# cwl_fixes_5

- [Open PR](https://github.com/galaxyproject/galaxy/compare/dev...jmchilton:galaxy:cwl_fixes_5?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/cwl_fixes_5)
- [Standing record](../../../../../agents/gx_standing/standing_branches/cwl_fixes_5/index.md) · [CWL project](../../../../../projects/cwl/index.md) · [Tracking history](tracking_history.md)

## Status

Standing branch for CWL conformance (`branches_implemented_needs_ci`), head `96af0310d25` with 84 conflicting paths against `dev` `7a37cb6d63d` on 2026-12-26.

No PR.

Last recorded CI passed CWL conformance and Docker integration but failed API and Python lint, with logs expired.

## Decisions

- Choose the PR split after replaying subworkflow mapping and running conformance tests.
- [Subworkflow mapping](../../../../../agents/gx_standing/standing_branches/subworkflow_mapping/index.md) supplies the generic behavior needed to replace CWL's local mapping code.
- 2026-12-27 — John abandoned the two standalone extractions. Keep supporting parser and test harness changes with the workflow feature they enable. See the [execution baseline](../../../../../agents/gx_standing/standing_branches/cwl_fixes_5/scatter_baseline.md) before splitting.
