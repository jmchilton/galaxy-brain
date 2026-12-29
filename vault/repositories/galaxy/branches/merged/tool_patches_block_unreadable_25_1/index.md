---
upstream_base_branch: release_25.1
pr: 25512
related_records:
  - galaxy/branches/tool_patches
  - galaxy/branches/tool_patches_25.1_followups
---

# Tool patches: don't load a tool whose security patch file Galaxy can't read

- [PR #25512](https://github.com/galaxyproject/galaxy/pull/25512)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/tool_patches_block_unreadable_25_1)

## Status

[#25512](https://github.com/galaxyproject/galaxy/pull/25512) merged into `release_25.1` 2026-12-28 as `dbba8d78096`; the rest of this section predates the merge.

At `3fed5a2ddd8`, which addresses Marius's three review comments (2026-12-25, none blocking); John approved `f5be6effea3` (2026-12-23) and hasn't reviewed the commits after it.

[#25512](https://github.com/galaxyproject/galaxy/pull/25512) is open against `release_25.1`, published without a Human Review section because there is no `human_review.md`.

CI was green at `5b4ca783360` and is running at `3fed5a2ddd8`.

## PR material

- [Description](pr_description.md), [titles](pr_titles.md) and [tags](pr_tags.md)
- [Polish debrief](polish_debrief.md), with open questions
- [Checklist](pr_checklist.md), [Codex review](codex_review.md) and [independent review](subagents/independent_review_2026-12-23.md) (first commit only)

## Decisions

- Fail hard: when Galaxy can't read a tool's security patch file, the tool isn't usable (John, [2026-12-17 on #25233](https://github.com/galaxyproject/galaxy/pull/25233#issuecomment-7817208617), reaffirmed 2026-12-23). This replaces the opposite behaviour on `tool_patches_25.1_followups`.
- Galaxy doesn't start when it can't read a listed collection (John, 2026-12-23).
- Files that say they are `compat` or `python2to3` don't block, unless the broken file keeps a later collection's security patch off the tool (John, 2026-12-23).
- No merge-forward branches for now: Marius's bot handles those, and the directions are in the PR body (John, 2026-12-23).
- Refusals compare each tool's own resolved path rather than caching `realpath` as Marius suggested: `Tool` resolves it at load, so no link can go stale.
- A restarted job handler fails a refused tool's running jobs; documented here, recovering them is a possible follow-up (Marius's review).
- A `mismatch`, or a patch held back by a site limit, still leaves the tool loading unpatched.
- The opposite behaviour (skip the unreadable check, apply the ops) is reverted on every tool patch branch (John, 2026-12-23), and tool-patches#2 is closed. [tool-patches#3](https://github.com/galaxyproject/tool-patches/pull/3), merged 2026-12-23, did the same for `galaxyproject/tool-patches`; its docs say #25512 is open, so edit those lines once it merges.
- No backport of Marius's `truevalue`/`falsevalue`/`format` comparison change (`36e02d8732c`): only 26.1's parameter models have those fields, and 26.1 got the engine and the change in one merge. His tests pass on `release_25.1` and `release_26.0` without it (2026-12-23).

## Diagnosed CI reds

- Converter tests, `CONVERTER_archive_to_directory`: unrelated, the run timed out reading from quay.io. The same test failed on `tool_patches_25.1_followups` at `30521c1fda6`, which doesn't touch converters.
- Test Galaxy packages (3.13), `test_model_store.py::test_export_invocation_to_ro_crate_archive`, at `5b4ca783360`: unrelated, RO-Crate validation lost its network connection (`RemoteDisconnected`).
