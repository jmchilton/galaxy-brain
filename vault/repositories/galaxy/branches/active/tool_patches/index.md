---
upstream_base_branch: dev
related_records:
  - galaxy/branches/tool_security_static_findings
  - galaxy/branches/tool_patches_static_findings
---
# Tool patch database: declarative patches applied at tool load

- [Open PR](https://github.com/galaxyproject/galaxy/compare/dev...jmchilton:galaxy:tool_patches?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/tool_patches)

## Status

Head `c30498d7cd6`, pushed (2026-12-08, t28; was `e1e2c455cf6`): docstrings of `invalid_selector_tags` and `invalid_selector_attributes` reworded to match the lint (c21646c): once `{` is refused, lxml checks no tag or attribute name, and a bad one just matches nothing. Pick of #25233 `bf2b81bb6e3`; PR-B `e712655ab8b`, 26.1 `57844787e12` (local), PR-C `80d45f0aa1b`. The lint now also refuses a root position child, so the two agree. Before that, head `e1e2c455cf6`, pushed (2026-12-08, t28; was `30b61eae266`): selector validation now also refuses `!=` (lxml's ElementPath matches nothing with it), attribute names lxml rejects, white space outside a quoted value, and namespaced (`{…}`) names outside a quoted value, in the lint's order and with its messages (collections' lint `596bc45`, `ad07b57`, `26f508f`). On Python 3.8 and 3.9, the tokenizer's `type!` + `=` reading is treated as `!=`. The `add_element` position child is checked with the lint's shape regex. Picks of `tool_patches_25.1` `c840f4529e7`, `cac66049f72`, `5f298e00521`, `0fe88a47246` and `7985b786b2b` (#25233's head). Engine 694 unit tests, app/tools 1174, scripts 65, integration 21. Both reviews approved with P3s; fixed. Fuzzed (137,358 selectors): Galaxy and the lint agree on every verdict and message. 0 selectors flagged in the private collection. PR-B `6b0e908ea4a`, 26.1 `49a42d1cd90` (local), PR-C `ecb96342b78` (engine equals dev's). Open: the position message wording still differs from the lint's.

Before that, head `30b61eae266`, pushed (2026-12-08, t28; was `b768eb2aff5`): patch selectors (op paths, the add_element parent and position child, check paths and `within`) are refused at load when a tag name is one lxml rejects or the ElementPath tokenizer can't read them, the same rule as the patch collections' lint (John: keep them in sync). Such a file is logged and skipped, instead of stopping the tool's load. Picks of `tool_patches_25.1` `683984535ec` and `f0160e7df96` (#25233). Engine 592 unit tests, app/tools 1174, integration 21. Review approved after one fix. 0 selectors flagged in the private collection.

Before that, head `b768eb2aff5`, pushed (2026-12-08, t28; was `2beedaaf309`): patch-file checks, carried from `tool_patches_25.1` (`6346d2327bb`, #25233's head) with `cherry-pick -x`.
- Patch files may carry `checks` (format owned by the patch collections): `absent` (`path`, optional `pattern`, `reason`) and `present` (optional `within`, `path`, optional `pattern`, `reason`). They're strict models.
- Ops stay first-collection-wins. Checks come from every collection's file for the tool, including shadowed and unusable ones, and run on the tool as finally loaded.
- A failing check gives the state `exposed` (report only; the tool loads), with the reasons, and one WARNING per tool per process. A tool whose only usable file is shadowed gets a `shadowed` state, so it shows in the admin API.
- A `present` check doesn't count an element whose `negate` reads true (John).
- The patch digest folds in every collection's files for the tool, so reloads and the store re-check when a check changes. `INDEX_SCHEMA_HASH` re-pinned to `38e61e69…`.
- Engine 556 unit tests, app/tools and scripts 1239, integration 21. Two reviews approved, P3 only.
- Measured: about +0.09 ms per tool to evaluate checks; YAML parsing dominates.
- Open: a security `mismatch` whose checks pass still counts as outstanding in tooling; a faster YAML loader; an op selector such as `inputs/{` passes validation and raises at apply (predates checks).

Before that, head `2beedaaf309`, pushed (2026-12-07, t28; was `949fcf7a524`): Marius's review of galaxyproject/galaxy#25233, carried from `tool_patches_25.1` (`d251bc07546`, #25233's head) with `cherry-pick -x`.
- His fixes: a lost shadowed patch logs at WARNING and the per-key shadow line at DEBUG; the library defaults `requirement_changes` to true; a toolbox reload expires a tool whose patch digest changed (keyed by the load-time patch key, so versionless tools match; the per-config database cache stays); relative `tool_patch_paths` resolve against `config_dir`; clearer reserved-id message; MANIFEST ships all builtin YAML; the field-order test is gone.
- Lenient metadata, strict ops (John): unknown or wrongly typed metadata is ignored or left out with one warning per file, so it no longer skips a file that then shadows later collections. Ops, script guards, file kind and the fields that decide whether ops apply stay strict. Unknown metadata enum values fall back to values that never loosen enforcement. Seven authoring-only validators moved to the collection's lint.
- `INDEX_SCHEMA_HASH` re-pinned to `7cf3fced…`. Engine 380 unit tests, `test/unit/app/tools` 1171, config 157, integration 16. Reviews approved (P3 only left). Open: dev's store re-parses local tools without a version attribute on every populate (speed only).

Before that, head `949fcf7a524`, pushed (2026-12-04, t28; was `e976a44172b`): the admin page says only compat changes are tied to a release, and security changes in a mixed file still apply on an older Galaxy. This fixes the second review's open item.

Before that, head `e976a44172b`, pushed (2026-12-04, t28; was `855b7ca671c`). Patch files may carry the patch collections' own metadata as real fields, which Galaxy accepts and ignores: `UpstreamRef` gains optional `merge_state` (`applied` or `mismatch`), `dropped` and `variant` (not required with `subset`), and `PatchFile` gains `provenance`, any mapping, as its last field (`0dd85530c56`). Patch digests and `format_version` are unchanged. The index schema hash is re-pinned, because patch state reuses `UpstreamRef`. `9fec6f1c280` and `0fdff1b570e` carry the 25.1 docs: links from the tool patch options to https://galaxyproject.github.io/tool-patches/ and a new admin page, `doc/source/admin/tool_patches.md`. `f1754901e34` and `e976a44172b` are review fixes. 318 tool patch unit tests, 1165 app/tools unit tests and 16 integration tests pass. Two reviews approved, with P3 findings only.

Before that, head `855b7ca671c`, pushed (2026-12-02, t28; was `16752cbb9bb`). Top-level `collection_fix` and `review_finding` keys are refused as unknown keys, like `authoring`; the `DEPRECATED_FLAGS` shim that dropped them is gone (John: no deprecated flags in a new feature). No patch file carries either key. The `review_finding` advisory code is unchanged. 288 `test_tool_patches.py` unit tests pass (24 flag-ignoring cases dropped, 3 refusal cases added), along with 1165 app/tools unit tests and 16 integration tests. Review approved.

Before that, head `16752cbb9bb`, pushed (2026-12-02, t28; was `9a0fda4beba`). John's decisions, as three commits on top:
- `f3ae4862e37` removes the tool patch job-cache rule. A job-cache hit for a patched tool reuses the old outputs, as for any tool.
- `79513fef9b6` stops the tool cache watching guarded scripts (`patch_watched_files`). The `script_sha256` guard itself stays, pending John's call on it.
- `16752cbb9bb` makes `tool_patch_requirement_changes` default to true.

Dropping the four job-cache and watcher commits from history conflicted, so they stay in history. 2323 related unit tests pass (32 skipped, 2 xpassed), along with 16 `test_tool_patches.py` integration tests and 29 upstream job-cache API tests. Review approved.

Before that, head `9a0fda4beba`, pushed (2026-12-01, t28). `ccf9de8ae8f` puts "does this collection have a file for this tool" behind a single predicate. `9a0fda4beba` refuses the removed `authoring` field as an unknown key: the patch database dropped it, and its generator now only drafts. 309 tool patch unit tests and 1229 related tests pass. Both reviews approved.

Before that, head `de243189e41`, pushed (2026-12-01, t28). Two changes, each with a "Baseline tests" commit first, both reviewed:
- **Job cache:** `35593cc4f7b` stops the job cache from reusing jobs of patched tools that don't consume dataset names. That includes the second search at the job handler.
- **First collection wins:** `de243189e41` makes the first `tool_patch_paths` collection with a file for a tool supply its patch. Later collections are listed as `shadowed` in the patch state, there is one log line per shadowed key, and the digest follows the collection order. A warning covers collections that share a name.

Two test fixes come with them: `e0d5cc7db7b` fixes a flaky tool cache watcher test, and `24db1ace588` covers mock tools in the tool cache tests. 1539 related unit tests and the 24 `test_tool_patches.py` integration tests pass. Open: what counts as "a file for a tool". Today any file for the key counts, including an override for another changeset.

Before that, head `4e6d3663fcd`, force-pushed with lease (2026-12-01, t28; was `de180fee4e0`). Eight commit messages were reworded, with the same trees, and `4e6d3663fcd` ("Use neutral example names and wording in tool patch tests") was added on top: example keys, upstream repo and advisory texts in the fixtures, plus one test tool comment. 503 related unit tests and the 18 `test_tool_patches.py` integration tests pass.

Before that, head `de180fee4e0`, pushed (2026-11-29, t28, John's decision relayed by t29): security ops and advisories need no upstream entry; `upstream` is an optional list of PR links. `collection_fix` and `review_finding` are deprecated: dropped before validation whatever their value, to be refused as unknown keys once collections stop writing them. Every other check is unchanged. No digest, index schema hash or `ENGINE_VERSION` change (unreleased; the collection's lint already refused the newly accepted files). 291 patch unit tests pass, and `test_tool_patches.py` passes 18 of 18. Review: `subagents/review_upstream_optional.md`. Re-picked on `tool_patches_static_findings` as `9570e90137c`.

Before that, head `49a530d185d` (2026-11-29, t28): the walk skips `patches/_lost_and_found`, the patch database's holding area for unreleased GitHub tools, exactly and quietly (`LOST_AND_FOUND` in `keys.py`). Nothing in it loads or enters the digest, which also closes a latent load path for files at shed-key depth under the area. Baseline `e875c517a89`; 286 tool patch unit tests pass. Review: `subagents/review_lost_and_found_skip.md`. Re-picked on `tool_patches_static_findings` as `33f58ce8eb7` and `e940c023b6e`.

Before that, on 2026-11-29 (t28), `script_sha256` guards and open advisories on applied patches were added: `2f850c8077a` (baseline), `20e8edcb227` (guard) and `1df19d85df7` (log). Head `1df19d85df7`, pushed (was `fb2a48ed604`). A missing, differing, escaping or unreadable script, or a tool without a directory, mismatches every unit of the file. The guard's outcome is folded into the patch digest, and the eager ToolCache watches the script. An applied unit with an advisory logs a warning naming the open code. 685 related unit tests pass (2 xpassed), and `test_tool_patches.py` passes 18 of 18. Review: `subagents/review_script_sha256_applied_advisories.md`. Open question for John: whether to warn only for `must_fix` advisories. Re-picked on `tool_patches_static_findings` as `45978ceef5f`, `85b41b26fb9` and `b51d8216b4f`.

Before that: implemented, re-scoped and re-hardened; revised for `collection_fix` patch files (2026-11-26), then on 2026-11-27 for `coverage/` no longer read (`a10f45acba4`), verbatim key segments (`469cb604a52`) and the `python2to3` kind (`d16178fc120`, `4993f7d8d92`); READY for polish and CI (head `fb2a48ed604`, pushed; was `92edd802ddb`). `fb2a48ed604` (2026-11-29) accepts `review_finding: true` patch files, on top of baseline commit `d74349dea90`. 231 tool patch unit tests and 629 related unit tests pass, and `test_tool_patches.py` passes 14 of 14. Review: `subagents/review_review_finding_advisories.md`. `92edd802ddb` (2026-11-28) shows `patches` to admins only, in both toolbox modes; review: `subagents/review_admin_only_patches.md`. `3939acde577` (2026-11-28) moves the tool patch red case to `identifier_single_unsanitized`, as branch 4's `9523131bb5b` does, because `identifier_single` is being cleaned on `stock_tools_review_clean`. 567 tool patch unit tests pass; the index schema hash is re-pinned twice, which invalidates deployed index bundles. Reviews: `subagents/review_python2to3.md`, `subagents/review_drop_verified.md`.

`tool_patches_static_findings` carries this branch's commits, including `e0a94aa8566`, `f531c63edc2` and `8bb1573a319` (re-picked there as `95e9796a7c3`, `a2ed7462327` and `dc28179fd66`; checked 2026-11-27). If this branch changes again, re-pick onto branch 4's head. The four 2026-11-27 commits are re-picked there as `97bf1c2067b..73910eec35c` (2026-11-28), and `92edd802ddb` as `2a259301e17` (2026-11-28). `d74349dea90` and `fb2a48ed604` are re-picked there as `3b442d8ad36` and `89bb6634c7e` (2026-11-29).

## Decisions

- Patches keyed by tool guid (or `_local/<id>`) and version, applied to the macro-expanded tree right after expansion, before storage: populator `process_tool` and eager `get_expanded_tool_source` call the same pure `galaxy.tool_util.patches` engine (John, 2026-11-25).
- Site policy `tool_patch_reproducibility` defaults to `ordinary_inputs`, `tool_patch_requirement_changes` to false, `tool_patch_paths` to `[]` (John, 2026-11-25). `tool_patch_requirement_changes` now defaults to true (John, 2026-12-02).
- No deprecated keys in a new feature: `collection_fix` and `review_finding` are unknown keys, refused (John, 2026-12-02).
- No job-cache rule for patched tools: a cache hit reuses the old execution's outputs (John, 2026-12-02). No tool cache watching of guarded scripts either; the `script_sha256` guard stays for now (John, 2026-12-02).
- Per-changeset override files are looked up by the changeset checked out on disk (`.hg/dirstate`), never `installed_changeset_revision` (John, 2026-11-25).
- Out of scope: admin endpoint, tool-form badge, `Job` column, live reload, authoring CLI, shipped patches.
- Fixtures are synthetic test tools only (`identifier_single`).
- `collection_fix: true` files load with security ops and no upstream entry, mirroring the collection checker; the flag isn't reported on patch state (file-level vs per-kind state) (2026-11-26).
- Tool ids and key segments are read verbatim, with no path encoding: the encoding refused 95 collection files of 18 tools with uppercase ids (John, 2026-11-27).
- New patch kind `python2to3`: generated text ops that convert a template that only compiles through Galaxy's Python 2 path, proven by the collection's deep lint to compile to the same module. Always `identical`, applied before security and compat ops, never demoted by site caps, and a mismatch raises no advisory (John, with Marius's permission, 2026-11-27).
- Galaxy reads only `collection.yml`, `codes.yml` and `patches/` from a collection. `coverage/` is the collection's own provenance: Galaxy no longer reads it, it leaves the digests, and `PatchState.verified` is gone. `verified` was never true for real content, because Galaxy hashed `to_string()` while coverage stores a c14n hash (John, 2026-11-27).
- `patches` in tool panel entries and /api/tools is admin-only (John, 2026-11-28).
- `review_finding: true` replaces an upstream entry for security advisories of review findings with no upstream fix (John, 2026-11-29). The rules:
  - It is written only when true and needs a security advisory.
  - It exempts only the advisory. Security ops still need an upstream entry or `collection_fix`, so a collection fix that leaves findings sets both flags.
  - It isn't reported on patch state, like `collection_fix`.
  - Galaxy also accepts it next to an upstream entry, and without `authoring: hand`, though the database's lint refuses both. This is an open question for John.
