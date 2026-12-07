# Test challenge review

Profile: gx_test_challenger · Model: Claude Opus 5.5 · Effort: medium · Reviewed commit: `399a4617d866fc1c0ceb8b70ddb69c8d08c6407f`

Read-only: no tests were run. No P1s. The API and integration tests sit at the right layer; the gaps are the workflow path from #21251, the job cache, and dropped collection outputs under extended metadata. No E2E test needed: no client change, and placeholders look like those of `when`-skipped steps. Test plan: [test_challenges_debrief.md](test_challenges_debrief.md).

## P2 1 - No workflow test, and workflows plan these outputs differently

#21251 is a workflow whose elements are *all* dropped. Both new tests map over the tool API with the kept element first, which takes a different path:

- The API expands a flat list to HDAs (`_collection_batch_values`), so `input_1.ext` evaluates when implicit collections are planned. If the first element is dropped, no collection is created.
- A workflow step passes `DatasetCollectionElement`s, which have no `ext`. The filter raises, `filter_output` swallows it and keeps the output. The collection is always created, and each job then drops its element, since `_collect_input_datasets` has swapped in the HDA by then.

So "decides once, with the first job's parameters" doesn't describe the reported case (traced statically, not run). The claim that Filter null handles the placeholders is also untested.

Fix: add a workflow framework test mapping `output_filter_by_element` into `__FILTER_NULL__`, with a mixed list starting with the dropped element (1 element kept) and an all-dropped list (0 kept).

## P2 2 - Job cache reuse is untested

The PR adds a `completed_job` branch for placeholder permissions, and changes the `io_dicts` output that `copy_from_job` pairs up. No test reruns a filtered map-over with `use_cached_job`.

Fix: an API test that reruns the map-over with the cache, checks each job's `copied_from_job_id`, and checks the placeholders again. Cover the late cache search too by renaming the inputs before a rerun.

## P2 3 - Extended metadata test doesn't consume a dropped collection output

#21251 fails on a dropped *discovered list* output, but `test_consume_mapped_output_with_per_element_filter` consumes only the flat `txt_only`. The child collection placeholder, including the empty one, is never serialized for a downstream job.

Fix: also consume `txt_only_list` in that test. `collection_list_or_nested_list_input` already accepts `list:list`.

## P3 1 - `test_io_dicts_skips_map_over_implicit_collections` repeats the API test

Per the PR, the API test fails in job preparation without this fix. The unit test checks the dict comprehension against hand-built models. Drop it, once reverting only the `io_dicts` hunk is confirmed to fail the API test.

## P3 2 - API test doesn't check the kept collection outputs

`test_map_over_with_output_filter_per_element` never looks at the kept pair, and checks only the kept list's count, so a job getting a sibling's elements could pass. `_check_implicit_collection_populated` reads the creation response, where the broken collections were also marked populated.

Fix: assert the kept pair's contents (`forward\n`, `reverse\n`) and the kept list's (`discovered\n`).
