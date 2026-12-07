# Performance challenge debrief: galaxy#25260

Profile: gx_performance_challenger. Model: Claude Opus 5.5. Effort: medium. Reviewed commit: 399a4617d866fc1c0ceb8b70ddb69c8d08c6407f

## `Job.io_dicts`: no cost

`JobToOutputDatasetCollectionAssociation.dataset_collection_instance` is `lazy="joined"` and `implicit_output_name` is a plain column. Both versions load the instance.

Measured on in-memory SQLite, cold session per job, 3 implicit collections. The base side is a hand-written equivalent of the old body:

| map-over size | base | PR |
|---|---|---|
| 100 | 7 statements, 0.64 ms | 7 statements, 0.64 ms |
| 2000 | 7 statements, 0.64 ms | 7 statements, 0.64 ms |

(Second of two runs each; the first base run at 100 was warm-up.)

## Placeholders

Synthetic loop: one placeholder HDA per element, real disk object store, file SQLite. No permissions, tool action or other outputs, so real per-job totals are higher.

| store | elements | seconds | statements/element | commits |
|---|---|---|---|---|
| uuid | 200 | 0.34 | 5 | 1 |
| uuid | 1000 | 1.83 | 5 | 1 |
| uuid | 3000 | 6.32 | 5 | 1 |
| id | 200 | 1.45 | 14 | 201 |
| id | 1000 | 8.13 | 14 | 1001 |
| id | 3000 | 30.86 | 14 | 3001 |
| id, flush before `set_skipped` | 200 | 0.50 | 9 | 1 |
| id, flush before `set_skipped` | 1000 | 2.86 | 9 | 1 |
| id, flush before `set_skipped` | 3000 | 8.75 | 9 | 1 |

About 2 ms per element on `uuid` stores, linear: fine. The `id` commits are P3 1 in the review.

## Considered, no finding

- Remote object stores (speculative, not measured): `create` makes an existence check and an empty upload per placeholder, synchronously during scheduling. Same as `when`-skipped jobs today.
- `excluded_outputs()` evaluates each output filter a second time per mapped job: a few `eval`s, no queries.
- `stage_addition` batches with the job's other outputs into one `add_pending_items`.

## Measurement plan, if wanted

On Postgres with `object_store_store_by: id`, map `output_filter_by_element` over 1000 elements where the first is kept and the rest dropped. Compare the `internals.galaxy.tools.execute.job_batch` timer and commit count with and without the flush.
