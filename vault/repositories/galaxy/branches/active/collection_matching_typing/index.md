---
upstream_base_branch: dev
related_records:
  - galaxy/branches/workflow_test_collection_types_26_2
  - galaxy/branches/empty_collection_matching_26_2
  - galaxy/branches/subworkflow_mapping
  - galaxy/branches/mapping_axes_model
---
# collection_matching_typing

- [Open PR](https://github.com/galaxyproject/galaxy/compare/dev...jmchilton:galaxy:collection_matching_typing?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/collection_matching_typing)

## Status

Status: `branches_need_decision`: rebased onto `dev` `7a37cb6d63d` at `cb69edc0b9d` (2026-12-26); re-polishing stopped at two failed checklist items pending the open question below.

No PR.

Fork CI on `cb69edc0b9d` just started; locally mypy, lint, 567 unit, 43 API and 5 framework workflow tests pass. The old head's only red (macOS startup) never got a runner.

[Test challenges](test_challenges_debrief.md) · [Codex](codex_review.md) · [Thermo-nuclear](thermo_nuclear_review.md) · [Baseline refactor](baseline_refactor.md) · [Scope evaluation](scope_evaluation.md) · [Re-scope](implementation_rescope_debrief.md) · [Checklist](pr_checklist.md) · [Description](pr_description.md) · [Titles](pr_titles.md) · [Tags](pr_tags.md) · [Polish](polish_debrief.md) · Earlier: [earlier_drafts/1/](earlier_drafts/1/), [earlier_drafts/2/](earlier_drafts/2/), [earlier_drafts/3/](earlier_drafts/3/)

## Open questions

- Keep the four `is None` checks in `workflow/map_over.py`? They were approved as having no visible effect, but some subworkflows mapped over an empty collection now fail or run jobs where `dev` ran none ([results](polish_debrief.md#the-open-question)). Recommended: apply [`map_over_checks_option.patch`](map_over_checks_option.patch), which restores `dev`'s checks there and keeps the `matching.py` fix.
- John (2026-12-26): refusing to match two empty collections of different types is a bug fix. The `matching.py` check goes to `release_26.2` on its own as `empty_collection_matching_26_2`, and reaches `dev` by merge-forward; this branch drops its copy after that.

## Decisions

- Extracted from the standing branch [subworkflow_mapping](../../../../../agents/gx_standing/standing_branches/subworkflow_mapping/index.md) at John's request (2026-11-23) so he can read it on GitHub. It was written against `dev`, not cherry-picked: the typing commits on #23676 (`2cf5712cef7`, `adf1054cb7a`, `3c824c6e146`) are interleaved with the axes model.
- Not behavior-neutral in three small places: unenumerated trees raise `NotImplementedError` where they raised `AttributeError` or a bare `Exception`; the map-over planner skips a nameless step input; `MatchingCollections.structure` no longer sets `when_values` on the shared `leaf`. The empty-collection differences under Open questions are separate from these.
- `subworkflow_mapping` and `mapping_axes_model` will conflict with this in `matching.py`, `structure.py`, `type_description.py`, `tools/execute.py`, `workflow/modules.py` and `mypy.ini` until rebased onto it.
- `MatchingCollections.structure` is now non-optional `BaseTree` (asserts; `for_collections` never builds a collection-less match).
- John (2026-11-23): full scope expansion per [scope evaluation](scope_evaluation.md): `is None` for linked-match and `map_over.py` structure checks, `get_collection` in `_structure_for_output`, fully type `type_description.py` and `registry.py`.
- `subworkflow_mapping` rebase onto this: its `map_over.py` `if linked_structure:` should become `is None`, unless the open question above goes the other way. Deferred: a source collection mapped over a subcollection type (e.g. `list:paired` over `paired`) still fails `_structure_for_output`'s shape check.
- John (2026-11-24): keep `test/unit/workflows/test_map_over.py` and add a framework guard for an empty-list subworkflow map-over (`subworkflow_map_over_empty_list.gxwf.yml`).
- Follow-up candidate: `verify_collection` skips `element_count: 0`, so `filter_null.gxwf-tests.yml`'s zero count asserts nothing.
