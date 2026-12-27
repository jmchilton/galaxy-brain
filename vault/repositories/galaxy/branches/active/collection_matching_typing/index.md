---
upstream_base_branch: dev
child_branches: mapping_axes_model
related_records:
  - galaxy/branches/workflow_test_collection_types_26_2
  - galaxy/branches/empty_collection_matching_26_2
  - galaxy/branches/subworkflow_mapping
---
# collection_matching_typing

- [Open PR](https://github.com/galaxyproject/galaxy/compare/dev...jmchilton:galaxy:collection_matching_typing?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/collection_matching_typing)

## Status

Status: `branches_need_decision`: polished at `1fcd0d181c0` on `dev` `7a37cb6d63d` (2026-12-27), except one failing checklist item that waits on the open question below.

No PR.

Fork CI on `1fcd0d181c0` is green except macOS startup, which never got a runner, and one integration job (host-services) that stopped on an HTTP 503; local results are in the [polish debrief](polish_debrief.md).

[Test challenges](test_challenges_debrief.md) · [Codex](codex_review.md) · [Thermo-nuclear](thermo_nuclear_review.md) · [Baseline refactor](baseline_refactor.md) · [Scope evaluation](scope_evaluation.md) · [Re-scope](implementation_rescope_debrief.md) · [Checklist](pr_checklist.md) · [Description](pr_description.md) · [Titles](pr_titles.md) · [Tags](pr_tags.md) · [Polish](polish_debrief.md) · Earlier: [earlier_drafts/1/](earlier_drafts/1/), [earlier_drafts/2/](earlier_drafts/2/), [earlier_drafts/3/](earlier_drafts/3/), [earlier_drafts/4/](earlier_drafts/4/)

## Open questions

- The `matching.py` `is None` check makes one more case fail than was known when it was ruled a bug fix. A subworkflow takes a pair and is mapped over an empty `list:paired`. A nested subworkflow inside it uses each pair twice, once mapped into a dataset input and once whole. It now fails with "Cannot match collection types."; `dev` completes it with no jobs, and with elements it works on both ([details](polish_debrief.md#the-open-question)). `empty_collection_matching_26_2` fails the same way. Options:
  1. Compare types only when at least one collection has elements. Tested: it fixes this case and still rejects an empty list linked with a non-empty one, but an empty `list` links with an empty `list:paired` again, which reverses that part of the 2026-12-26 decision.
  2. Fix the planner first, so an empty map-over plans the nested subworkflow's inputs as a non-empty one does. This could be `mapping_axes_model`'s job. Not tried.
  3. Accept it.

  Recommended: 1 for `release_26.2`, with 2 as the longer-term fix.

## Decisions

- Extracted from the standing branch [subworkflow_mapping](../../../../../agents/gx_standing/standing_branches/subworkflow_mapping/index.md) at John's request (2026-11-23) so he can read it on GitHub. It was written against `dev`, not cherry-picked: the typing commits on #23676 (`2cf5712cef7`, `adf1054cb7a`, `3c824c6e146`) are interleaved with the axes model.
- Not behavior-neutral in three small places: unenumerated trees raise `NotImplementedError` where they raised `AttributeError` or a bare `Exception`; the map-over planner skips a nameless step input; `MatchingCollections.structure` no longer sets `when_values` on the shared `leaf`. The empty-collection changes from the `matching.py` fix are separate from these.
- `mapping_axes_model` was rebased onto this on 2026-12-27. `subworkflow_mapping` will conflict with this in `matching.py`, `structure.py`, `type_description.py`, `tools/execute.py`, `workflow/modules.py` and `mypy.ini` until rebased onto it.
- `MatchingCollections.structure` is now non-optional `BaseTree` (asserts; `for_collections` never builds a collection-less match).
- John (2026-11-23): full scope expansion per [scope evaluation](scope_evaluation.md): `is None` for the linked-match structure check (and for `map_over.py`'s, undone 2026-12-27), `get_collection` in `_structure_for_output`, fully type `type_description.py` and `registry.py`.
- `subworkflow_mapping` and `mapping_axes_model` rebases onto this: keep the truthiness checks on the enclosing structure in `map_over.py` (`if linked_structure:` there); don't switch them to `is None`. Deferred: a source collection mapped over a subcollection type (e.g. `list:paired` over `paired`) still fails `_structure_for_output`'s shape check.
- John (2026-12-26): refusing to match two empty collections of different types is a bug fix. The `matching.py` check goes to `release_26.2` on its own as `empty_collection_matching_26_2`, and reaches `dev` by merge-forward; this branch drops its copy after that.
- John (2026-12-27): `map_over.py` keeps `dev`'s four truthiness checks, because `is None` made some empty subworkflow map-overs fail or run jobs. `test_map_over.py` stays and now pins `dev`'s behavior, and two framework workflows guard it.
- John (2026-11-24): keep `test/unit/workflows/test_map_over.py` and add a framework guard for an empty-list subworkflow map-over (`subworkflow_map_over_empty_list.gxwf.yml`).
- Follow-up candidate: `verify_collection` skips `element_count: 0`, so `filter_null.gxwf-tests.yml`'s zero count asserts nothing.
