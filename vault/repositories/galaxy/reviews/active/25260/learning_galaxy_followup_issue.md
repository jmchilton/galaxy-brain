# Research updates from galaxyproject/galaxy#25260

Reviewed commit `399a4617d866`, against merge-base `9e31d024d1e`.

## Stale documentation at the baseline

These conflicts exist without this PR.

### `vault/research/Component - Collection Models.md`

- **When implicit elements are filled (1.2 "Special Sentinel", 9.5 step 3, and the "Implicit Collection Creation" diagram):** the note says when jobs complete, through `BoundCollectionBuilder`. `DefaultToolAction.execute` attaches each job's HDA or child collection when the job is created. `BoundCollectionBuilder` fills only collections whose elements are discovered at runtime.
- **Element constraint (1.2):** the note says `__init__` enforces exactly one of `hda_id`, `ldda_id` and `child_collection_id`. `__init__` also accepts `UNINITIALIZED_ELEMENT`, which sets none. The check on populated collections is `__strict_check_before_flush__`.

### `vault/research/Component - Collection Tool Execution Semantics.md`

- **"Implicit Collection Creation":** the quoted `precreate_output_collections` loops over every `self.tool.outputs`. Output filtering, naming and structure now come from `plan_implicit_outputs`, which skips outputs filtered out under example parameters.

### `vault/research/Component - Workflow Invocation Models.md`

- **`expression.json` outputs:** the line references for `set_skipped` (`:5661-5676`) and `is_skipped` (`:5651-5659`) have drifted. They start at `:6045` and `:6036` in the merge-base's `lib/galaxy/model/__init__.py`.

## Post-merge activities

Apply these only if and after #25260 merges.

### `vault/research/Component - Collection Tool Execution Semantics.md`

- Under "Output Collection Creation", add output filters in a map-over: the collection-level decision uses example parameters, then each job decides again, and a dropped element becomes a skipped placeholder (an empty collection if the structure is discovered). If the example parameters drop the output, there is no collection.

### `vault/research/Component - Collection Models.md`

- 9.5: job creation also fills elements of filter-dropped outputs. These placeholders are not job outputs.
- 1.2: serializing an element with no child raises `InconsistentDatabase`.

### `vault/research/Component - Workflow Invocation Models.md`

- Skipped placeholders no longer come only from `when`. One from an output filter sits inside a mapped collection, and its job isn't skipped and doesn't list it as an output.

### Pending research request

- `vault/agents/gx_research/todo/job_output_associations.md`: if the PR has merged when the note is written, list `Job.io_dicts` among the readers that skip implicit HDCAs. Otherwise mark it as proposed.
