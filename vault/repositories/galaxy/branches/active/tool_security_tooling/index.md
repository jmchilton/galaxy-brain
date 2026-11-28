---
upstream_base_branch: dev
parent_branch: tool_patches_static_findings
---
# Tool security tooling: admin UI and API for patches and findings, CLI report, developer tools

- [Open PR](https://github.com/jmchilton/galaxy/compare/tool_patches_static_findings...tool_security_tooling?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/tool_security_tooling)

## Status

IN PROGRESS: both phases implemented and reviewed (`phase1_debrief.md`, `phase2_debrief.md`, `subagents/`). Rebased onto branch 4 `2a259301e17` (admin-only patch states) on 2026-11-28: head `a12f78072a2`, force-pushed (was `5214e985d5d`). Two conflicts: phase 1's baseline checked that regular users see patches, and duplicated a branch 4 test; branch 4's versions kept, the baseline commit is now "Baseline tests: stored static review payloads". After the rebase: 1563 related unit tests pass, and the three integration files (admin API, tool patches, static findings refusal) pass 46 of 46. Not yet hardened; open questions for John are in the debriefs.

## Decisions

- One branch on top of branch 4 (`tool_patches_static_findings`), so patches and the refusal can be released without the tooling, while the tooling has both patches and findings in core (John, 2026-11-28).
- Two implementation phases done one after the other: server components and UI first, then the CLI and developer tooling (John, 2026-11-28).
- The plan's open questions are taken at their recommended answers until John says otherwise.
