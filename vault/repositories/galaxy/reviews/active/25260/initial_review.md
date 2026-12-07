Profile: default. Model: Claude Opus 5.5. Effort: medium. Reviewed commit: 399a4617d866fc1c0ceb8b70ddb69c8d08c6407f (merge-base 9e31d024d1e).

# Verdict

The approach is right: fill the hole when the job is created instead of teaching every reader to tolerate it. The `io_dicts` fix is correct for all callers I traced. Nothing must block merging. There are two P2s, both in the placeholder block: one turns a working job into a creation failure, and one breaks downstream job caching. No Galaxy server or test was run for this review; only the collection builder was exercised directly.

# Findings

## P2 1: A dropped dynamic `paired_or_unpaired` or `record` output makes job creation fail

`lib/galaxy/tools/actions/__init__.py` passes `element_identifiers=[]` to `create_dataset_collection` for dynamic outputs. That goes through `builder.build_collection`, so the collection type validates zero elements. `paired_or_unpaired` (as the outermost rank) rejects that, and so does `record`. The exception comes out of `execute`, so the job isn't created and the map-over's collections are marked failed. On the merge-base the job ran and left a hole.

Evidence: `build_collection(<paired_or_unpaired plugin>, {})` in the PR worktree raises `RequestParameterInvalidException: Incorrect number of datasets - 1 or 2 datasets is required`. `list`, `paired` and `list:paired_or_unpaired` accept zero elements. The full map-over wasn't run.

Fix: do what a kept dynamic output does under `skip`: create it with `elements=ELEMENTS_UNINITIALIZED`, then `mark_as_populated()`. Set `element_count = 0` too, since that path leaves it `None` and the new API test asserts 0.

## P2 2: Placeholders get a new `Dataset` on a job cache hit, so downstream jobs miss the cache

With `completed_job` set, normal outputs reuse the cached job's `Dataset`, but `skipped_placeholder` always passes `create_dataset=True`. Job search matches inputs on `dataset_id` (`_build_stmt_for_hda`, and the HDCA signature in `_build_stmt_for_hdca`). Each cached rerun therefore produces an implicit collection that differs in the placeholder elements, and every job consuming that collection, or mapped over such an element, runs again. `when`-skipped steps don't have this problem: the search accepts `SKIPPED` jobs and their outputs reuse the cached dataset.

For collection consumers this also looks like a regression: the HDCA signature inner-joins HDAs, so the old holes were ignored and the collections compared equal.

Evidence: from reading the code, not run.

Fix: on a cache hit, reuse the dataset of the matching placeholder. It isn't a job output, so find it through the cached job's implicit HDCA (`output_dataset_collection_instances` by name) and its `ImplicitCollectionJobs` order index. Create a new one if the cached job wasn't mapped or its element is empty. If that is more than this PR should carry, list it under "Not covered". Extend an existing mapped job-cache API test with `output_filter_by_element` plus a consumer.

## P3 1: The label of a dropped output is now rendered and can fail the job

`skipped_placeholder` calls `planner.name(output, data)`, which fills the label template without a fallback. Until now a filter also guarded its output's label, so a label reading e.g. datatype-specific metadata was only rendered for elements that have it. An error there now stops a job that previously ran. `ExecutionTracker.output_name` already falls back for the implicit collection. Fall back the same way here, or use the implicit collection's approach of a default name.

## P3 2: Placeholders don't get propagated tags

`handle_output` calls `data.copy_tags_to(preserved_tags.values())`; `skipped_placeholder` doesn't. The PR says downstream sees the same values as for a `when`-skipped step, but those keep `name:` tags. One-line fix.

## P3 3: The placeholder block would be better as a method (optional)

`DefaultToolAction.execute` gains two more closures and about 50 lines. The collection half repeats the mapped branch of `OutputCollections.create_collection` (resolve type, `create_dataset_collection`, assign `child_collection`), differing only in not recording `out_collections[name]`. Splitting that branch into a method both call would remove the repetition and keep P2 1 from diverging again. The two `set_skipped` loops could share one `ObjectStorePopulator`, which would also keep a skipped job's outputs and placeholders in the same store.

# Checked, no finding

- **Plan versus job filters.** `plan_implicit_outputs` evaluates filters on the first job's params; `excluded_outputs` on the job's `incoming`, which also has `dbkey`, `__input_ext`, `chromInfo` and element identifiers. A filter reading those raises on the plan side and so keeps the output, so the collection exists and placeholders cover the jobs that drop it. The opposite case (first job drops) is called out in the PR.
- **`io_dicts`, both values.** A mapped job's own part comes from `output_dataset_collections`, so kept outputs are unchanged. Markdown resolution checks `out_data` first. The model store's editable ids and metadata export get narrower only for dropped outputs. Rerun with remap improves: the job ends up linked to its own HDCA and the inherited implicit one under one name, and its own now always wins.
- **The earlier decision on #25067** rejected filtering `io_dicts` by implicit-collection-jobs id, partly because older imports lack that link. This PR uses `implicit_output_name`, which imports keep, and fixes a case that analysis didn't consider (dropped collection outputs, where nothing overwrites the implicit HDCA).
- **Imported mapped jobs** never get `output_dataset_collections` back (`implicit_output_dataset_collection_mapping` is exported but not imported). Copying a collection output from one through the job cache was wrong before and stays wrong. Pre-existing.
- **Refactor commit.** Behavior-preserving; the dropped assertion restated `known_outputs`, which returns `[]` for dynamic outputs.
- **Other paths.** `skip` jobs, anonymous users, `set_output_hid`, `flush_job=False` and rerun remap behave as for other outputs. Placeholder permissions are defined on the cache path. Object store choice matches `when`-skipped outputs. Actions overriding `execute` don't get placeholders, as expected.
- **Tests.** No existing assertion was weakened.
