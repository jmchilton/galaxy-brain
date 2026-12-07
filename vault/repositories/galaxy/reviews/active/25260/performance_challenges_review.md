# Performance review: galaxy#25260

Profile: gx_performance_challenger. Model: Claude Opus 5.5. Effort: medium. Reviewed commit: 399a4617d866fc1c0ceb8b70ddb69c8d08c6407f

Verdict: no blocking performance problem. One optional P3, only for object stores with `store_by: id`. `Job.io_dicts` costs nothing extra. Measurements: [performance_challenges_debrief.md](performance_challenges_debrief.md).

## P3 1: Placeholders commit the half-built map-over once per affected job on `store_by: id` stores

`set_skipped` calls `object_store.create`. With `store_by: id` the new dataset has no id yet, so `_get_object_id` calls `StorableObject.flush()`, which is a `session.commit()`. `_execute` in `lib/galaxy/tools/execute.py` otherwise passes `flush_job=False` and commits the batch once. Now each job with a dropped output commits, expiring every loaded object.

In a SQLite model of the placeholder loop, 3000 dropped elements took 30.9 s and 3001 commits, against 8.8 s and 1 commit with a flush first. `uuid` stores commit once either way (6.3 s).

From reading, not reproduced: that commit also persists the batch's earlier jobs before they get a handler. `_execute` assigns handlers in the creating transaction to avoid this, so a failure later in the batch could leave them stuck in `new`.

Jobs skipped by `when` already do this; the PR extends it to ordinary map-overs.

Suggested fix, above the `if skip:` block so both paths get it:

```python
if skip or placeholders:
    # Datasets need ids here, or an object store that stores by id commits the session.
    trans.sa_session.flush()
```

Trade-off: on `uuid` stores the extra flush adds about 4 statements per placeholder (an update plus an HDA version row). Limiting it to `id` stores avoids that.
