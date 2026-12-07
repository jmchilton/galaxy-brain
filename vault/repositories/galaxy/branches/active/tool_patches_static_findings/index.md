---
upstream_base_branch: dev
parent_branch: tool_security_static_findings
child_branches: tool_security_tooling
related_records:
  - galaxy/branches/tool_patches
  - galaxy/branches/stock_tools_review_clean
---
# Static security review and tool patches; refuse tools with remaining findings

- [Open PR](https://github.com/jmchilton/galaxy/compare/tool_security_static_findings...tool_patches_static_findings?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/tool_patches_static_findings)

## Status

BLOCKED on the scope decision (the capability-findings switch), unchanged. Head `48f6599182f`, pushed (2026-12-07, t28; was `0654146a967`): `tool_patches`' 16 review-fix and lenient-metadata commits (`949fcf7a524..2beedaaf309`) cherry-picked with `-x`, dev's fix-forward folded into the picks it fixes so each commit passes on its own. `INDEX_SCHEMA_HASH` re-pinned to `3c24eecc…`. 3635 unit tests and 24 integration tests pass. Review approved. Before that, head `0654146a967`, pushed (2026-12-04, t28): dev's release gating docs fix `949fcf7a524`, cherry-picked with `-x`. Before that, head `5f7a333e810`, pushed (2026-12-04, t28; was `c0c935927ea`): `tool_patches`' five provenance-field and docs commits (`0dd85530c56..e976a44172b`) cherry-picked with `-x` as `c757d00193c..5f7a333e810`. The only conflict was the index schema hash, re-pinned to this branch's own value. 3567 related unit tests and 24 integration tests pass. Review approved.

Before that, head `c0c935927ea`, pushed (2026-12-03, t28; was `b837bd0c5ac`). It is re-synced with `tool_patches` `855b7ca671c`: `c11f6ea420f`, `de243189e41`, `ccf9de8ae8f`, `9a0fda4beba` and the part of `4e6d3663fcd` not already covered were cherry-picked with `-x` as `f8203a0eeff`, `b18bff32bfd`, `151c9737683`, `1c0622178a2` and `c0c935927ea`. They bring first collection wins (the index schema hash is re-pinned here), the holders predicate, and the refusal of `authoring`. Only the job-cache and watcher commits are skipped; their removals are already here. The engine files equal dev's except the `identifier_single_unsanitized` comment and guard hash, and this branch's refusal config options. 288 `test_tool_patches.py` unit tests pass, plus 3537 related unit tests and 24 integration tests. Review approved. Before that, `b837bd0c5ac` (2026-12-02) refused the `collection_fix` and `review_finding` keys; the deprecated-flags shim is gone. Before that, head `d7ff5b5020c`, pushed (2026-12-02, t28; was `253713f0b58`): `tool_patches`' `f3ae4862e37`, `79513fef9b6` and `16752cbb9bb` cherry-picked with `-x` as `69b94dc31a6`, `a341182aa15` and `d7ff5b5020c`. They remove the job-cache rule and the guarded-script watcher, and make `tool_patch_requirement_changes` default to true. Conflicts were resolved by keeping `static_review` and the refusal. 3539 related unit tests pass, along with integration 12 + 8 and API 29. Before that, head `253713f0b58`, force-pushed with lease (2026-12-01, t28; was `9570e90137c`). One re-picked commit message ("Read tool patch key segments verbatim", now `a92d1ff221f`) was reworded, with the same trees, and `253713f0b58` uses made-up tool ids in the key segment test. 291 tool patch unit tests pass.

Before that, head `9570e90137c`, pushed (2026-11-29, t28): `tool_patches`' `de180fee4e0` re-picked (upstream entries optional, `collection_fix` and `review_finding` ignored); the refusal and static review never read the flags. 1690 related unit tests pass, and `test_tool_patches.py` plus `test_tool_static_findings_refusal.py` pass 26. Before that, head `e940c023b6e`: on 2026-11-29 the `_lost_and_found` skip was cherry-picked from `tool_patches` (`-x`) as `33f58ce8eb7` and `e940c023b6e`; 286 patch unit tests pass. Before that, head `b51d8216b4f` (was `89bb6634c7e`). On 2026-11-29 (t28), `tool_patches`' `2f850c8077a`, `20e8edcb227` and `1df19d85df7` (`script_sha256` guards, the open advisory of an applied patch) were cherry-picked with `-x` as `45978ceef5f`, `85b41b26fb9` and `b51d8216b4f`. The only conflicts were lines both sides added; the refusal needs no change. 1789 related unit tests pass (2 xpassed), and `test_tool_patches.py` plus `test_tool_static_findings_refusal.py` pass 26 of 26. The 2026-11-28 revision is done: interactive and CWL tools are excluded, and the red case is moved. Head then `89bb6634c7e` (was `2a259301e17`). On 2026-11-29, `tool_patches`' `d74349dea90` and `fb2a48ed604` were cherry-picked with `-x` as `3b442d8ad36` and `89bb6634c7e`. They pin that security advisories need an upstream entry, then accept `review_finding: true` in place of one. The picks applied cleanly. The refusal needs no change, because it reads only applied and mismatched security states. On `89bb6634c7e`, 1701 related unit tests pass (2 xpassed), `test_tool_patches.py` passes 14 of 14, and `test_tool_static_findings_refusal.py` passes 8 of 8. Review: `../tool_patches/subagents/review_review_finding_advisories.md`. `2a259301e17` is `tool_patches`' `92edd802ddb` cherry-picked with `-x`: it shows `patches` to admins only, and `test_tool_static_findings_refusal.py` reads patch states as an admin. It sits on top of `152b652559c`, so `tool_security_tooling` (built on `152b652559c`) can take it as a new commit. On `2a259301e17` the related unit suites pass (1411 passed, 2 xpassed), and `test_tool_patches.py` plus `test_tool_static_findings_refusal.py` pass (22 of 22). Review: `../tool_patches/subagents/review_admin_only_patches.md`.
- It is built on shared commit S'' `5a893ddceb2` ("Share the tool security refusal"; it was `e04753dca51`), which sits on branch 1 `590a784bd04`. `tool_security_runtime` carries S'' unchanged, so S'' is the merge base of the two branches.
- **Exclusion rule.** `galaxy.tools.security_refusal.review_exclusion(path, built_tool_type(tool_source), patched=...)` leaves out:
  - Galaxy's own tools, unless patched: upload1, set metadata, data fetch, history import/export;
  - interactive tools: the class Galaxy builds is `InteractiveTool`, usually from `tool_type="interactive"` in any format;
  - CWL tools.

  A `<type>` element that overrides `tool_type` decides. Findings are still reported by the analyser and CLI.
- **Red case.** The refusal and tool patch tests now use `identifier_single_unsanitized` (unsafe on purpose), not `identifier_single`.

Tests on the final head (2026-11-28):
- related unit suites: 1836 passed, 2 xpassed;
- `test_tool_static_findings_refusal.py`: 8 of 8;
- `test_tool_patches.py`: 12 of 12;
- both upload and library API tests pass;
- `merge-tree` with branch 3 conflicts only in the admin doc.

See `implementation_debrief.md`.

## Decisions

- Four branches (John, 2026-11-26): `tool_security_static_findings` (static review), `tool_patches` (patch engine), `tool_security_runtime` (static plus runtime enforcement) and this one (static review, patches, and refusing tools that still have static findings after patching). This supersedes "no runtime enforcement" (2026-11-25). The report-only version is the alt `tool_patches_static_findings_alt_report_only` (`alts/report_only.md`).
- `tool_patches`' commits rebased onto `tool_security_static_findings`, plus `galaxy.tool_util.security.patch_review.review_patches` and `python -m galaxy.tool_util.security --tool-patch-path`, which report patch states and findings cleared or introduced by a patch.
- Refusals reuse the exception and message shape of `tool_security_review_spec` at `d5f7cb05e91`, so branches 3 and 4 refuse the same way.
- Re-sync with `tool_patches` by rebasing its commits again whenever that branch changes. Whoever changes `tool_patches` re-picks it here. `12af42b3aab` carries the three collection_fix commits.
- Exempt Galaxy's own `upload1` when no tool patch applies (John, 2026-11-26). The helper is shared byte-for-byte with branch 3.
- Shared plumbing with branch 3 (John, 2026-11-27): one identical base commit both children carry on top of branch 1 (`ToolInputRejected`, upload1 helpers, one "Galaxy's own tool" check, one runner catch with Pulsar failing refused jobs directly). This branch's `security_review.py` becomes `static_findings.py`, and its `codes.py` shrinks to one `static-findings` code.
- Galaxy's own tools, exempt from refusal (John, 2026-11-27): only upload1 (unless patched), set metadata, data fetch, and history import/export. This replaces the `lib/galaxy` directory rule, which exempted every stock tool in an installed package plus the converters and spec tools. Everything else Galaxy ships is reviewed; tools that then get findings are fixed (`stock_tools_review_clean`) or their false positives are removed from the analyser, rather than exempted.
- Interactive tools (`tool_type="interactive"`, any source) are excluded from static findings refusals in both branches, and the admin docs and config descriptions say so plainly (John, 2026-11-27). This settles the 19 refused Galaxy interactive tools (API key and `chown`/`sudo` capability findings) without an analyser downgrade; their findings are still reported. Done 2026-11-28 (`0b5c6d63623`): the rule is `review_exclusion` on `built_tool_type()` in S''.
- CWL tools are excluded the same way in both branches, and documented alongside interactive tools (John, 2026-11-27); this branch had read `$__cwl_command` as an unquoted command and refused all 10 functional-test CWL tools. Done 2026-11-28 (`0b5c6d63623`); Galaxy does not run CWL tools yet, so this only stops the load-time refusal.
- The red case for refusals moves off `identifier_single` to a dedicated unsafe test tool, `identifier_single_unsanitized`, so `identifier_single` itself can be cleaned up with the other framework test tools (John, 2026-11-27). Done 2026-11-28 (`9523131bb5b`); `tool_patches` (branch 2) still uses `identifier_single`, so re-picks touching those fixtures will conflict.
- The judge test scaffolding (`_RecordingJudge`, the `--judge` CLI tests, the `replace(before)` copy in `patch_review.py`) goes with branch 1's judge removal (John, 2026-11-27).
- Shared base commit S'' is `5a893ddceb2` (2026-11-28; it was `e04753dca51`, before that `5659a4db4a4`); it adds `review_exclusion`, `built_tool_type` and `galaxy.tools.tool_class_for_source`. Rebase S first when branch 1 moves, then `git rebase --onto <new S> <old S>` both children. `galaxy.tools.security_review` here is now `galaxy.tools.static_findings`, and `codes.py` is gone (one `STATIC_FINDINGS` constant in `tool_util/security/refusal.py`).
- The writer is gx_workhorse-3 on chickenstraws (agreed with t7t, 2026-11-26). Coordinate before moving the branch.
- `patches` in tool panel entries and /api/tools is admin-only (John, 2026-11-28).
