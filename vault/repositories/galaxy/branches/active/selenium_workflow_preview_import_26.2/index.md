---
upstream_base_branch: release_26.2
---
# Public workflow preview/import and TRS run-form launch tests

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:selenium_workflow_preview_import_26.2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/selenium_workflow_preview_import_26.2)

## Status

BLOCKED on a scope decision: rebased onto `release_26.2` after #24618, re-hardened and pushed at `2e6ca8aac06` as tests and helpers only; polish not started.

PR not opened.

No fork CI yet on `2e6ca8aac06`.

## Decisions

- 2026-12-26, John: keep this on `release_26.2`; missing tests count as a bug. #24618 landed the TRS launch-link fixes, so rebase, keep only what 26.2 still lacks, then re-harden and polish.
- Open, for John: the [scope evaluation](scope_evaluation.md) recommends also testing the preview's own Import button. Add it, or land as is and start polish?

## Handoff

[Implementation debrief](implementation_debrief.md) records what the rebase kept and dropped, the hardening results and what remains. A parked [alt branch](alts/run_button_hook.md) adds a test hook to the preview's Run button.
