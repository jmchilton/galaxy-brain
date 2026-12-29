---
pr: 24524
upstream_base_branch: dev
related_records: galaxy/branches/issue_23902_qualified_output_references
---

# upgrade_advice_structured_like

[#24524](https://github.com/galaxyproject/galaxy/pull/24524) merged into `dev` 2026-12-16 as `88d5d0059b1`; the rest of this record predates the merge.

Status: `ci_wait` — approved and PR opened as draft 2026-10-27 ([#24524](https://github.com/galaxyproject/galaxy/pull/24524)), awaiting CI. Base: `dev`, head `cc649c94509` (approved `a9580538c98` + mypy `str()` fix for lxml-stubs `str | bytes`, squashed into tip commit).

Tool upgrade advisor: `structured_like` advice 18.01→26.0 (fixes #23884) plus 26.1/26.2 migrations and advisor bug fixes.

[PR description](pr_description.md) · [Titles](pr_titles.md) · [Tags](pr_tags.md) · [Polish](polish_debrief.md) · [Implementation](implementation_debrief.md) · [Initial](initial_implementation_debrief.md) · [Re-scope](implementation_rescope_debrief.md) · [Scope eval](scope_evaluation.md) · [Codex](codex_review.md) · [Thermo-nuclear](thermo_nuclear_review.md) · [Test challenges](test_challenges_debrief.md) · [Baseline refactor](baseline_refactor.md) · [Alt: original scope](alts/original_scope.md) · [Tracking history](tracking_history.md)

## TICK — 2026-10-12

Current fork tip `051335c00d16014676ba36536437085cde720353` conflicts with dev in `lib/galaxy/tool_util/linters/output.py`, `lib/galaxy/tool_util/xsd/galaxy.xsd`. The overlapping production behavior/schema or linter changes require a substantive reconciliation; left branch intact under the automatic small/mechanical-conflict limit. Existing workflow status and review decisions remain.


## GOOD_MORNING — 2026-10-13

Current fork head `051335c00d16014676ba36536437085cde720353` conflicts with actual dev in `lib/galaxy/tool_util/linters/output.py`, `lib/galaxy/tool_util/xsd/galaxy.xsd`. The overlapping output linter/schema changes require deliberate reconciliation; branch left intact.

## Morning refresh — 2026-10-16

Conflict preview against `origin/dev` at `051335c00d16014676ba36536437085cde720353` found overlapping changes in 2 paths (`lib/galaxy/tool_util/linters/output.py`, `lib/galaxy/tool_util/xsd/galaxy.xsd`). These include behavior/schema/assertion changes beyond a small mechanical rebase; fork and development worktree left intact. Existing status/review holds remain.
