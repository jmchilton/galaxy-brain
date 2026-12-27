Run via Claude Opus 5.6 (claude-opus-5-6) at high effort; checklist and strengthening subagents Claude Opus at high effort.

# Polish debrief: collection_matching_typing (2026-12-27)

Pushed at `1fcd0d181c0`, on `dev` `7a37cb6d63d`. Every polishing step has run, but **one checklist item still fails and needs John's decision**, so the branch stays in `branches_need_decision`. The 2026-12-26 rebase is in [earlier_drafts/4/](earlier_drafts/4/).

## The open question

The `is None` check in `matching.py` breaks an empty map-over that works on `dev`. A subworkflow takes a `paired` input and is mapped over a `list:paired`. A nested subworkflow inside it uses each pair twice: a dataset input maps over it, and a `paired` input takes it whole. API results from [`probes/test_probe_nested_mixed.py`](probes/test_probe_nested_mixed.py):

| Code | Empty `list:paired` | With elements |
| --- | --- | --- |
| `dev` | completes, no jobs | completes, jobs run |
| This branch | fails, "Cannot match collection types." | completes, jobs run |
| `release_26.2` | completes, no jobs | completes, jobs run |
| `release_26.2` plus `empty_collection_matching_26_2` | fails, same message | completes, jobs run |
| This branch, comparing types only when a collection has elements | completes, no jobs | completes, jobs run |

For an input with only `collection_type`, the planner's `_declared_collection_input_types` falls back to the outer structure's type, but an empty structure is falsy. So the empty run plans the whole-collection input as mapped too, and the two inputs get different structures. `dev` hid that by replacing the first empty structure.

The last row is a one-line change, tried in a scratch worktree and not committed:

```python
if self.linked_structure is None or (not self.linked_structure and not structure):
```

It still rejects an empty list linked with a non-empty one. It lets an empty `list` link with an empty `list:paired` again, which John ruled a bug on 2026-12-26 (4 unit cases pin that ruling and would change; the API test for it would too).

## What changed since `cb69edc0b9d`

- `map_over.py` has `dev`'s four truthiness checks back. Its only difference from `dev` is the nameless-input skip.
- `test_map_over.py` now goes through `plan_map_over` and pins zero slices for an empty subworkflow map-over.
- Two new framework workflows, `subworkflow_map_over_empty_list_unmapped_input` and `subworkflow_map_over_empty_nested_list`.
- `Tree.compatible_shape` compares types before raising `NotImplementedError` for an unenumerated tree. The typing commit had lost `dev`'s "Cannot match collection types." there; a test pins it.
- The `is None` commit is now the same patch as `f04ec3b6bfa` on `empty_collection_matching_26_2`, so it should drop out after the merge-forward.

## Red/green

| Test | `cb69edc0b9d`'s `map_over.py` | Restored checks |
| --- | --- | --- |
| `test_map_over.py` (2 tests) | 2 failed | 2 passed |
| `subworkflow_map_over_empty_nested_list` | failed: invocation reached "failed" | passed |
| `subworkflow_map_over_empty_list_unmapped_input` | failed: expected line "0", got "2" | passed |
| `subworkflow_map_over_empty_list` | passed | passed |

The two new workflows check the output's type and a counted value, because `verify_collection` skips `element_count: 0`.

## Tests on `1fcd0d181c0`

- Unit: 573 passed, 2 skipped. API: 46 passed. Framework workflows: 26 passed.
- Full mypy: no errors in 2,759 files. ruff clean; `make format` changed nothing.
- One framework run hung after 20 passes, when the machine's `/tmp` quota ran out during an upload. The rerun was clean.

## Fork CI

Both reds on `cb69edc0b9d` are unrelated to this branch:

- **Test Galaxy release script** (run 52008316831): `test/release.sh` checks the fork's `master`, which is still at 19.05 with `VERSION_MINOR = None`. `dev`'s runs upstream pass. Updating the fork's `master` should fix it.
- **macOS startup** (run 52008317044): no runner picked up the jobs.

## Strengthening round

One round. Applied: the `list:paired` example (mine used a shape whose nested invocation already fails on `dev` with elements), the test gap stated under Risks, the DCE fix's limited reach, and two highlighted sentences against likely misreadings.

Not applied: a sentence saying tools and workflows need no changes, which depends on the open question; and the 24,720-case comparison in the description, which stays in the checklist ([script](probes/compare_generated_plans.py)).

## Snapshot

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/collection_matching_typing/differential-review/snapshots/20261227T065603Z-revision-1fcd0d181c0b.json
  revision @ 1fcd0d181c0b vs origin/dev (merge-base 7a37cb6d63d3)
  since 20261226T205748Z-revision-cb69edc0b9de:
    commits: 0 same, 4 rebased, 2 changed, 1 new, 1 dropped
    hunks:   53 carried, 2 changed, 11 new, 7 dropped
```

Against November's polished `7fc6c4d3317`, compared in a scratch record:

```
  since 20261227T065605Z-polishing-7fc6c4d3317e:
    commits: 0 same, 3 rebased, 3 changed, 1 new, 1 dropped
    hunks:   52 carried, 2 changed, 12 new, 7 dropped
```

The three `matching.py` hunks John marked reviewed keep their IDs. The phase is `revision` because polishing isn't finished.

## Left over

- `dev` bug: a subworkflow mapped over a non-empty `list:list:paired` into a `paired` input fails on a bare assert in `_consume_outer_structure`.
- Optional follow-up: `ImplicitOutputPlan.structure` could be `BaseTree`, with return types on `_structure_for_output` and `_mapped_output_structure`.
- Backport the DCE identifier fix too, or keep it on `dev`? Open since November.
