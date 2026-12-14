---
upstream_base_branch: dev
parent_branch: tool_patches_static_findings
---
# Tool security tooling: admin UI and API for patches and findings, CLI report, developer tools

- [Open PR](https://github.com/jmchilton/galaxy/compare/tool_patches_static_findings...tool_security_tooling?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/tool_security_tooling)

## Status

IN PROGRESS: both phases implemented and reviewed (`phase1_debrief.md`, `phase2_debrief.md`, `subagents/`).

Head `4f283cf3332`, pushed (2026-12-14, t28; was `c59361d8e9a`): branch 4's 16 new picks (the earlier-unit rule, help and label ignored in the parameter-model comparison, more tooling API), cherry-picked with `-x`. No pins or client changes. Unit 4617, scripts 74, integration 21 + admin API 24. Review approved after fixes. Before that, head `c59361d8e9a`, pushed (2026-12-09, t28; was `018cffe038b`): branch 4's 18 new picks (#25233's patch-format fixes and the public tooling API), cherry-picked with `-x`. In the fold commit: `INDEX_SCHEMA_HASH` re-pinned (`2a04f074…`), the ToolAssessment, ScanDocument, ToolChain and ToolboxReport digests re-pinned with format versions kept at 1, and `schema.ts` regenerated (a `CollectionRef` description only). Unit 4222, scripts 74, integration 21 + admin API 24; `vue-tsc` clean. Review approved. Before that, head `018cffe038b`, pushed (2026-12-08, t28; was `d02c8d1610c`): the docstring rewording picked from branch 4 `44df8268cb0`. Before that, head `d02c8d1610c`, pushed (2026-12-08, t28; was `007dd7d618e`): branch 4's five selector validation picks (`!=`, attribute names, white space, namespaced names), no conflicts. Engine 697 unit tests, 3125 unit, scripts 74, integration 21 + admin API 24; no client change. Before that, head `007dd7d618e`, pushed (2026-12-08, t28; was `947a8bbbee9`): branch 4's selector validation picks, and a security `mismatch` whose checks pass is no longer outstanding unless its advisory says `vulnerable: true` (John); the UI says "fixed some other way (checks pass)". `exposed`, failed checks and no checks stay outstanding. ToolSecurity vitest 33, `vue-tsc` clean, integration 21 + admin API 24. Review approved. Open: the generated `revision_mismatch` advisory's `vulnerable: "unknown"` is settled by passing checks (for John); the UI still shows a red badge next to "fixed some other way". Before that, head `947a8bbbee9`, pushed (2026-12-08, t28; was `32338ea9f6d`): branch 4's 17 patch-file checks picks plus two commits of ours. `exposed` counts as an outstanding advisory (`--fail-on advisory`, the advisories filter, the chain), and the admin UI shows exposed/shadowed badges, a Checks column and the failing reasons. `schema.ts` regenerated; `INDEX_SCHEMA_HASH` and the four format digests re-pinned with format versions kept at 1. 3992 unit tests, 45 integration tests and 32 vitest tests pass; `vue-tsc` is clean. Review approved. Open for John: a security `mismatch` whose checks pass still counts as outstanding. Before that, head `32338ea9f6d`, pushed (2026-12-07, t28; was `1a7c1a4079c`): branch 4's 16 review-fix and lenient-metadata picks, cherry-picked with `-x`. The admin patch file view gains `ignored` (metadata Galaxy ignored or left out), with a small info alert on the tool patches page; `schema.ts` regenerated; `INDEX_SCHEMA_HASH` and the ToolboxReport, ToolAssessment, ScanDocument and ToolChain digests re-pinned with format versions kept at 1. The report CLI's `--tool-patch-path` stays relative to the working directory. 3815 unit tests, 40 integration tests and 29 vitest tests pass; `vue-tsc` is clean. Review approved. Before that, head `1a7c1a4079c`, pushed (2026-12-04, t28): branch 4's release gating docs fix `0654146a967`, cherry-picked with `-x`. Before that, head `798bc88055b`, pushed (2026-12-04, t28; was `52624569d75`): branch 4's provenance-field and docs picks, cherry-picked as `4cec837bfeb..798bc88055b`. Folded into `4cec837bfeb`: the index schema hash re-pin, `schema.ts` regenerated (`UpstreamRef` gains `merge_state`, `dropped` and `variant`, with no UI), and the ToolAssessment, ScanDocument, ToolChain and ToolboxReport digests re-pinned with format versions kept at 1. 3744 unit tests, 40 integration tests and 28 vitest tests pass, and `vue-tsc` is clean. Review approved. Open: whether format versions should stay at 1 when a digest moves (review P3); the message of `4cec837bfeb` quotes branch 4's re-pin values ahead of this branch's.

Before that, head `52624569d75`, pushed (2026-12-03, t28; was `6bdf90861d0`). It carries branch 4's re-sync with `tool_patches` (`14f5103eb9c..52624569d75`, picks of `f8203a0eeff..c0c935927ea`): first collection wins, the holders predicate, and the `authoring` refusal. The tooling's own changes are folded into the picks they belong to, so each commit passes on its own:
- `PatchState.shadowed` in the admin API and the client schema, with no UI;
- the scan, report, assessment and chain format digests re-pinned, with format versions kept at 1.

Unit tests pass at every commit (418 in the six affected files at the head). `test_tool_security_admin_api.py` plus `test_tool_patches.py` pass 40 at the head, ToolSecurity vitest passes 28, and `vue-tsc` is clean (it needs `NODE_OPTIONS=--max-old-space-size=8192`). Review approved after one fix. Before that, `6bdf90861d0` (2026-12-02) refused the `collection_fix` and `review_finding` keys.

Before that, head `a0a44d87bb6`, pushed (2026-12-02, t28; was `f454bc86dec`): branch 4's `69b94dc31a6`, `a341182aa15` and `d7ff5b5020c` cherry-picked cleanly as `5cd7bb8b47f`, `ebaa9fde21e` and `a0a44d87bb6`. They remove the job-cache rule and the guarded-script watcher, and make `tool_patch_requirement_changes` default to true. It is not rebased onto branch 4, which would rewrite 25 pushed commits. 3717 related unit tests pass, along with integration 44 and API 29.

Before that, head `f454bc86dec`, force-pushed with lease (2026-12-01, t28; was `85e6c9afde8`). It carries branch 4's reworded commit `a92d1ff221f` (same trees), and `f454bc86dec` uses made-up tool ids in the key segment test. 294 tool patch unit tests pass. The remote `tool_security_tooling_pre_rebase_ed6fa77d6a7` branch was deleted; the local one stays.

Before that, head `85e6c9afde8`, force-pushed with lease (2026-11-29, t28), after rebasing onto branch 4 `9570e90137c` with no conflicts (old head `ed6fa77d6a7` kept as `tool_security_tooling_pre_rebase_ed6fa77d6a7`, also pushed). The admin patch file view, API schema and page no longer carry `collection_fix` or `review_finding` (fields removed; unreleased); a file with no upstream entry shows no PR list. 1495 related unit tests pass, vitest 28 of 28, `vue-tsc` is clean, and the admin API plus tool patch integration tests pass 42.

Before that, head `ed6fa77d6a7` (2026-11-29, t28): rebased onto branch 4 `e940c023b6e` for the `_lost_and_found` skip, with no conflicts (was `29368bd4c45`, kept locally as `tool_security_tooling_pre_rebase_29368bd4c45`). The admin patch file view serves only loaded paths, so it never reaches the area. 1490 related unit tests pass.

Before that, on 2026-11-29 (t28) it was rebased onto branch 4 `b51d8216b4f` (`script_sha256` guards, applied advisories). `29368bd4c45` was added on top: `outstanding_advisories` counts a vulnerable advisory on an applied unit, the admin list shows the advisory code, and the tool page says it is still open after the patch. The chain engine's review cache key now includes guard outcomes under each revision's tree. Head `29368bd4c45`, force-pushed with lease (was `dbf35e634ba`, kept locally as `tool_security_tooling_pre_rebase_dbf35e634ba`). 1967 related unit tests pass (2 xpassed), ToolSecurity vitest passes 28, `vue-tsc` is clean, and the admin API plus tool patch integration tests pass 42 of 42. This closes the open `outstanding_advisories` item below. Review: `../tool_patches/subagents/review_script_sha256_applied_advisories.md`.

Before that, on 2026-11-29 it was rebased onto branch 4 `89bb6634c7e` (`review_finding` patch files). The head is `dbf35e634ba`, force-pushed with lease (was `a12f78072a2`, kept locally as `tool_security_tooling_pre_rebase_a12f78072a2`). The rebase had no conflicts. Three commits were added on top:
- `924e4dd998f`: baseline tests for the admin patch file view.
- `362ebc01f14`: `review_finding` in `ToolPatchFileView`, the client schema and the admin page.
- `dbf35e634ba`: `fixed_in: none` is shown as "no fixed version known", and the chain summary skips it.

Test results after this work:
- related unit suites: 1874 passed, 2 xpassed;
- ToolSecurity vitest: 24 passed;
- `vue-tsc`: clean;
- `test_tool_security_admin_api.py`: 24 of 24.

Review: `../tool_patches/subagents/review_review_finding_advisories.md`. Open from it: `outstanding_advisories` ignores a vulnerable advisory on an applied unit. This predates the change and also affects `partial_fix`.

Earlier, rebased onto branch 4 `2a259301e17` (admin-only patch states) on 2026-11-28: head `a12f78072a2`, force-pushed (was `5214e985d5d`). Two conflicts: phase 1's baseline checked that regular users see patches, and duplicated a branch 4 test; branch 4's versions kept, the baseline commit is now "Baseline tests: stored static review payloads". After the rebase: 1563 related unit tests pass, and the three integration files (admin API, tool patches, static findings refusal) pass 46 of 46. Not yet hardened; open questions for John are in the debriefs.

## Decisions

- One branch on top of branch 4 (`tool_patches_static_findings`), so patches and the refusal can be released without the tooling, while the tooling has both patches and findings in core (John, 2026-11-28).
- Two implementation phases done one after the other: server components and UI first, then the CLI and developer tooling (John, 2026-11-28).
- The plan's open questions are taken at their recommended answers until John says otherwise.
