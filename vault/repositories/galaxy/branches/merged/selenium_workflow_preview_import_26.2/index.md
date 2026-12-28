---
upstream_base_branch: release_26.2
pr_title: "[26.2] Test public workflow import from the preview and TRS launch links that open the run form"
pr: 25551
---
# Public workflow preview/import and TRS run-form launch tests

- [PR #25551](https://github.com/galaxyproject/galaxy/pull/25551)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/selenium_workflow_preview_import_26.2)

## Status

Approved by John (PR-open launch, 2026-12-27) at `d7af0650dd1`.

[#25551](https://github.com/galaxyproject/galaxy/pull/25551) merged into `release_26.2` 2026-12-28 as `6ef9add46e4`.

Fork CI greenish: Tool framework red is GitHub's raw file host answering 503 (3 deferred-data tool tests), macOS 3.11 startup never got a runner.

The published Human Review cites `ef7bf72fdea`, a snapshot from before the re-scope onto #24618; `d7af0650dd1` was not in that review.

## Decisions

- 2026-12-26, John: keep this on `release_26.2`; missing tests count as a bug. #24618 landed the TRS launch-link fixes, so rebase, keep only what 26.2 still lacks, then re-harden and polish.
- 2026-12-27, John: expand the scope as the scope evaluation recommended (test the preview's own Import button), then polish.

## Handoff

[Implementation debrief](implementation_debrief.md) records what the branch holds, the hardening results and what was not run. [Re-scope debrief](implementation_rescope_debrief.md) covers the expansion. Two alt branches are parked: the [original scope](alts/original_scope.md) and a [test hook on the preview's Run button](alts/run_button_hook.md).

## Polish

[PR description](pr_description.md), [titles](pr_titles.md), [tags](pr_tags.md), [checklist](pr_checklist.md) and the [polish debrief](polish_debrief.md), which lists open questions.
