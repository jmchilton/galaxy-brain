Run via Claude Opus 5.6 (claude-opus-5-6) at high effort; review and checklist subagents Claude Opus at high effort, CI check Sonnet at low.

# Rebase and re-polish debrief: collection_matching_typing (2026-12-26)

Rebased and pushed at `cb69edc0b9d`. **Polishing stopped at the checklist (step 3)**: two items fail over a regression that needs John's decision, so the strengthening round wasn't run. The November polish is in [earlier_drafts/3/](earlier_drafts/3/).

## The open question

The four `is None` checks in `workflow/map_over.py` (`9466bd8d462`) were approved because an empty subworkflow map-over was thought to schedule zero jobs either way. It doesn't. Measured through the API with [`probes/`](../../probes/):

| Mapped-over collection is empty | `dev` | This branch | `dev`'s `map_over.py`, rest of the branch |
| --- | --- | --- | --- |
| Subworkflow over `list:list:paired`, inner `paired` input | scheduled | fails, no details | scheduled |
| Subworkflow over `list:list`, inner `paired_or_unpaired` input | scheduled | fails, no details | scheduled |
| Subworkflow over `list`, unmapped list of 3 into a `multiple="true"` input | 0 jobs | 3 jobs | 0 jobs |
| Same, with the mapped input on the same tool | 0 jobs | fails, "Cannot match collection types." | 0 jobs |
| Tool linking an empty `list` with an empty `list:paired` or `list:list` | 200 | 400, "Cannot match collection types." | 400 |

With elements in the mapped-over collection, `dev` already fails the first two and runs 3 jobs for the next two, so `dev`'s non-empty path has these bugs and the branch extends them to the empty case. The last row comes from the `matching.py` check, which fixes the empty-list-first bug.

`map_over_checks_option.patch` (since applied and removed; it was against `cb69edc0b9d`) puts `dev`'s four checks back and drops `test_map_over.py`, which pins the behavior behind the failures. It keeps the nameless-input skip and the `matching.py` fix. I recommend it, with a test for the empty map-over added.

## Rebase

- Old head `7fc6c4d3317` on `dev` `7dd58b00674`, kept as `backup/collection_matching_typing_pre_dev_rebase_20261226`. The worktree's stale local `47d70d843f6` held nothing the hardened history lacks: its extra lines are earlier wordings of the same typing.
- One conflict, in `type_description.py`: kept `dev`'s `split_collection_type` (already fully annotated, one caller, which passes a string) and the branch's annotated `can_map_over`.
- One mypy error from a clean merge: `dev`'s `0d9fdc6f11a` added input-default branches to the `when` loop in `SubWorkflowModule.execute`. Fixed in the typing commit with `value: StepInputReplacement`.
- Checked by review with no change needed: the new output planning and preview code (it now also gets the DCE identifier fix), `map_over_type`, filtered-out elements, the nameless-input skip beside `dev`'s new connection check.

## Snapshot

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/collection_matching_typing/differential-review/snapshots/20261226T205748Z-revision-cb69edc0b9de.json
  revision @ cb69edc0b9de vs origin/dev (merge-base 7a37cb6d63d3)
  first snapshot: 7 commits, 17 files, 62 hunks
```

It says "first snapshot" because earlier ones are on John's Mac. Compared in a scratch record against the polished `7fc6c4d3317`:

```
  since polishing-7fc6c4d3317e:
    commits: 0 same, 4 rebased, 3 changed, 0 new, 0 dropped
    hunks:   61 carried, 0 changed, 1 new, 0 dropped
```

The new hunk is the `StepInputReplacement` annotation. The three `matching.py` hunks John marked reviewed keep their IDs.

## Commits

`0532fa6beb4` baseline tests · `9d7be009597` prep · `7fffbe82ac9` dead code · `8dc709b274a` typing · `9466bd8d462` `is None` fix · `79c65fb6d28` DCE fix · `cb69edc0b9d` neighbor typing

## Tests

- Unit, on `cb69edc0b9d`: 567 passed, 2 skipped (`test/unit/data/dataset_collections`, `test/unit/workflows`, `test_execution.py`, `test_meta_expansion.py`).
- API: 43 passed (`default_identifier_source`, empty list, `paired_or_unpaired`, sample sheet and subworkflow map-over tests, including the branch's two). Framework workflows: 5 passed, including `subworkflow_map_over_empty_list`. Both ran one annotation before the final head.
- ruff, black and isort clean on the changed files. Full `make mypy`: no errors in 2,759 files.
- Fork CI on the old head: the only red, macOS startup, never got a runner.

## Left over

- `dev` bug: a subworkflow mapped over a non-empty `list:list:paired` into a `paired` input fails on a bare assert in `_consume_outer_structure`.
- Optional follow-up: `ImplicitOutputPlan.structure` could be `BaseTree`, with return types on `_structure_for_output` and `_mapped_output_structure`.
- The November debrief's question stands: backport the two user-visible fixes, or keep them on `dev`?
