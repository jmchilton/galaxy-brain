---
upstream_base_branch: release_26.2
---
# Public workflow preview/import and TRS run-form launch tests

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:selenium_workflow_preview_import_26.2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/selenium_workflow_preview_import_26.2)

## Status

Polished and ready for John's final review at `d7af0650dd1`: tests and helpers only, no code change since hardening.

PR not opened.

Fork CI on `d7af0650dd1`: Playwright and Integration Selenium pass, the new published-workflow tests included; the Tool framework red is GitHub's raw file host answering 503, macOS startup got no runner, and Tool form harness is still queued.

## Decisions

- 2026-12-26, John: keep this on `release_26.2`; missing tests count as a bug. #24618 landed the TRS launch-link fixes, so rebase, keep only what 26.2 still lacks, then re-harden and polish.
- 2026-12-27, John: expand the scope as the scope evaluation recommended (test the preview's own Import button), then polish.

## Handoff

[Implementation debrief](implementation_debrief.md) records what the branch holds, the hardening results and what was not run. [Re-scope debrief](implementation_rescope_debrief.md) covers the expansion. Two alt branches are parked: the [original scope](alts/original_scope.md) and a [test hook on the preview's Run button](alts/run_button_hook.md).

## Polish

[PR description](pr_description.md), [titles](pr_titles.md), [tags](pr_tags.md), [checklist](pr_checklist.md) and the [polish debrief](polish_debrief.md), which lists open questions.
