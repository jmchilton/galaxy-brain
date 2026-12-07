# learning_galaxy: #25260

- Profile: `learning_galaxy`
- Model: Claude Opus 5.5
- Effort: medium
- Reviewed commit: `399a4617d866fc1c0ceb8b70ddb69c8d08c6407f` (merge-base `9e31d024d1e`)

Architecturally interesting: it's a bug fix, but it changes what a mapped-over output collection can contain, and what `Job.io_dicts` returns for every mapped job.

## Before this PR

**Output filters run twice in a map-over.** `ExecutionTracker.plan_implicit_outputs` runs them once, with example parameters, to choose which implicit collections to precreate. `DefaultToolAction.execute` runs them again for each job. The code admits the first is a guess, because a filter can vary by element.

**Elements are filled when jobs are created, not when they finish.** Precreation makes one empty `DatasetCollectionElement` per job and output. Creating the job then attaches its new HDA or child collection. A dropped output attaches nothing, and `finalize` marks the collection populated without checking.

```mermaid
flowchart TD
    Plan["plan_implicit_outputs<br/>filters on example parameters"] --> Pre["Precreate implicit HDCA<br/>one empty element per job"]
    Pre --> J1["Job 1: filter keeps output"]
    Pre --> J2["Job 2: filter drops output"]
    J1 --> E1["element 1 = HDA"]
    J2 --> E2["element 2 = nothing"]
    E1 --> Fin["finalize: populated = ok"]
    E2 --> Fin
    Fin --> Down["Downstream job export<br/>fails on element 2"]
```

**A mapped job has two kinds of collection link.**

| Job attribute | Points to | In a map-over |
|---|---|---|
| `output_dataset_collection_instances` | an HDCA | the whole implicit collection, linked to every job |
| `output_dataset_collections` | a `DatasetCollection` | only this job's part, for collection outputs |

`io_dicts` merged both by output name, so the job's own part usually overwrote the shared HDCA. A job that dropped the output had no part of its own, and the shared HDCA leaked through with its siblings' datasets in it.

## What this PR changes

**1. A filter-dropped element gets a value.** If an implicit collection exists but this job's filter drops the output, the job fills its element at creation:

| Output | Element becomes |
|---|---|
| Dataset | a skipped placeholder: hidden `expression.json` holding `null` |
| Collection, structure known | the same structure, with a placeholder at each leaf |
| Collection, structure discovered at runtime | an empty, populated collection |

This reuses the null value of a `when`-skipped step, so null-aware tools such as Filter null and pick_value work unchanged.

**2. The placeholder belongs to the collection, not the job.** A `when`-skipped job owns its null outputs. Here the job still runs, so the placeholders stay out of `out_data`, and the tool is never asked to write them.

**3. `io_dicts` means "this job's own outputs".** It now ignores any HDCA with an `implicit_output_name`, the rule `Job.output_hdas` already used.

```mermaid
flowchart TD
    Job["Create mapped job"] --> Q{"Job's filter<br/>keeps the output?"}
    Q -- yes --> Real["Create output"]
    Real --> Rec["Record as job output"]
    Real --> El["Implicit collection element"]
    Q -- no --> Has{"Implicit collection<br/>precreated?"}
    Has -- yes --> PH["Create skipped placeholder"]
    PH --> El
    Has -- no --> None["Nothing to fill"]
    Rec --> IO["io_dicts, tool command, metadata"]
```

### What to carry forward

- **The first decision still wins.** If the example parameters drop an output, there is no collection, even if later jobs produce that output.
- **Skipped has two sources now.** `is_skipped` no longer implies a skipped job. A placeholder from a filter has no job output association, so code that goes from dataset to creating job finds none.
- **A placeholder is `ok` immediately,** while the job that dropped the output may still be queued.
- **Empty can mean skipped.** For discovered collections, "filtered out" and "ran and found nothing" look the same.

## Interesting code choices

- **One structure walk, two kinds of leaf.** `known_element_identifiers(output, create_element)` takes the leaf constructor as a callback. Real outputs pass `handle_collection_part`, which registers job outputs. Placeholders pass a function that doesn't.
- **The membership test is the map-over test.** `name in dataset_collection_elements` is true only when the planner precreated a collection for that output. No extra flag records that the two filter runs disagreed.
- **The invariant was already written down.** `DatasetCollectionElement.__strict_check_before_flush__` asserts that elements of a populated collection have a child. The PR fixes the producer, where #24613 would have made the exporter tolerate empty elements.
- **Old data fails with a name.** Serializing an element that is already empty raises `InconsistentDatabase` with its identifier. Existing collections aren't repaired.

## Research requests

- `vault/agents/gx_research/todo/job_output_associations.md` (already pending; added this PR's need)
