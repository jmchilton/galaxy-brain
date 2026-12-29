---
upstream_base_branch: release_25.1
related_records:
  - galaxy/branches/tool_security_static_findings
  - galaxy/branches/tool_security_runtime
  - galaxy/branches/tool_patches_static_findings
  - galaxy/branches/stock_tools_known_findings
  - galaxy/branches/stock_tools_review_clean_26_0
  - galaxy/branches/stock_tools_review_clean_26_2
pr: 25235
---
# Stock tools that pass the static security review (upload1 without getVar)

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_25.1...jmchilton:galaxy:stock_tools_review_clean?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/stock_tools_review_clean)

## Status

[#25235](https://github.com/galaxyproject/galaxy/pull/25235) merged into `release_25.1` 2026-12-07 as `63ca838bfa3`; the rest of this section predates the merge.

READY with decisions (`implementation_debrief.md`). Head `4d129e82ea3`, 42 commits on `release_25.1`: the 26 stock-tool commits, 14 test-tool commits, and the sample sheet baseline test and fix; the 26.1 alt `_alt_release_26_1` is at `6f3605415a7`, and both are pushed to `jmchilton`. `4d129e82ea3` (2026-11-29, t28, John's request) fixes `exit_code_from_file`: Cheetah's `\$` let the outer shell write the dataset's content into `sh -c`'s program text, a true high `nested-interpreter` under the spec analyser. The program is now single-quoted and reads the path from `$1`. A numeric file exits with its number; anything else makes `exit` fail. The spec analyser reports nothing for it, `test_filter_failed_list{,_paired}` and `test_filter_failed_mapping` pass, and the XML validates. It is cherry-picked as `6f3605415a7` on the 26.1 alt and `30d0162cee4` on `stock_tools_known_findings`. The accepted findings of the framework test tools are listed and checked on the child-of-branch-1 branch `stock_tools_known_findings`.

#25235 is merged forward to dev (2026-12-09). The 26.2 step (#25302) kept 26.2's `identifier_{single,collection,all_collection_types}.xml`, dropping the fix there; the fix is the dev-form versions from `22feb23fb4b`. Tools added after 25.1 are handled per release, starting with `stock_tools_review_clean_26_0` (`implementation_debrief.md` in `earlier_drafts/6/`).

No PR; CI not run.

## Decisions

- Clean branch on `origin/release_25.1` (retargeted from release_26.1 at John's request, 2026-11-27), independent of the four tool-security branches. It changes stock tool XML only, so Galaxy's own tools pass the review the other branches add (John, 2026-11-26).
- `upload1` is reworked so it no longer needs `getVar`, or otherwise reviews clean, without adding findings. The other stock tools follow.
- Stock tools that the security tests use as examples of findings stay as they are.
- The review is measured with the analyser from `tool_security_static_findings`; this branch doesn't carry it.
- upload1 keeps `getVar`; it is exempted in the review on branches 3 and 4 instead (John, 2026-11-26).
- Published as-is, including fixes the private triage judged exploitable (John, 2026-11-26).
- joiner2 and shrimp_wrapper fixed. HiGlass `uploaded_genomes`, the sample_sheet newlines and the analyser false positives are deferred (John, 2026-11-26).
- The reshaped (PR-shaped) history is adopted, and the branch was force-pushed with a lease over `dcd4d5eb9a1` (John, 2026-11-27).
- The `./` and `--` argv changes (Jupyter tools, HiGlass, `git clone --`, the optparse tools) are fine on release_26.1. They change the words passed but not their meaning (John, 2026-11-27).
- The second scope evaluation's two fixes are taken: ML Jupyter's repository mode compares with `pull_repo`, and Extract Genomic DNA reads stderr as bytes (John, 2026-11-27). On 25.1 the stderr fix is a `cherry-pick -x` of upstream #23411 (`bdc35a1f6c2`, `bec0bd9966b`), so the branch merges forward into 26.2 and dev cleanly.
- Framework test tools in test/functional/tools are cleaned up here too (John, 2026-11-27). They are quoted with `shlex.quote` without changing what each tool tests, and they are their own group of commits on top. Deliberate security examples, feature-testing tools, analyser false positives, CWL and YAML tools, and the red cases of branches 1, 3 and 4 are left alone. The `collection_type_source*` path-traversal mediums and the option-injection lows on no-prefix echoes were accepted. The regex decision below clears the mediums and the identifier lows; the `cheetah_casting` and `unicode_stream` lows stay accepted.
- `identifier_single` is cleaned up here as well. Branch 4's red case moves to a new `identifier_single_unsanitized` tool on branch 4 (`tool_patches_static_findings`), not here.
- On 25.1, the three `collection_type_source*` tools that 25.1 lacks are dropped. The three identifier tools whose dev-only prefix form 25.1 lacks are quoted in their 25.1 form. `config_vars` drops its `$__app__` branch, because no test on 25.1, 26.1 or dev reaches it.
- Framework test tools clean element identifiers with the IUC regex; real tools keep shlex.quote for exact values (John, 2026-11-28). Collection element keys count as identifiers. Collection names, `directory_uri`, `unicode_stream` and `cheetah_casting` keep `shlex.quote`. The regex-everywhere evaluation stays on `_alt_regex_identifiers` (`alts/regex_identifiers.md`).
- Acceptance pass with the spec analyser `e4da83767c8` (2026-11-28): every remaining stock-tool finding is exempt (own tools), an analyser false positive (listed in `implementation_debrief.md` for the spec branch), or HiGlass' unreachable `uploaded_genomes`. Test-tool findings are known failures in `framework_tools_known_findings.yml` on `stock_tools_known_findings`, checked by a unit test there.
- The sample_sheet newlines are fixed (tab, CR and LF become a space). HiGlass `uploaded_genomes` stays: its code raises before rendering, and fixing it would switch on an untested feature.
