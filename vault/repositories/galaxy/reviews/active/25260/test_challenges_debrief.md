# Test challenge debrief

Profile: gx_test_challenger · Model: Claude Opus 5.5 · Effort: medium · Reviewed commit: `399a4617d866fc1c0ceb8b70ddb69c8d08c6407f`

Nothing was edited or run. Findings: [test_challenges_review.md](test_challenges_review.md).

## Each test

| Test | Verdict |
| --- | --- |
| `test_map_over_with_output_filter_per_element` (API) | Keep; strengthen (P3 2) |
| `test_consume_mapped_output_with_per_element_filter` (integration) | Keep; also consume `txt_only_list` (P2 3) |
| `test_io_dicts_skips_map_over_implicit_collections` (unit) | Drop; repeats the API test (P3 1) |
| `test_export_collection_element_without_object` (unit) | Keep; only legacy rows reach the error, which the API can't create |
| `output_filter_by_element.xml` | Keep; empty `<tests>` is fine, its behavior needs a map-over |

No mocks to replace beyond the existing `_mock_app`. Both API-driven tests use populators. No E2E test needed.

## Test plan

1. **Workflow (P2 1)**: `lib/galaxy_test/workflow/output_filter_by_element_mapped.gxwf.yml` and `.gxwf-tests.yml`, patterned on `filter_null.gxwf.yml`: list input → `output_filter_by_element` → `__FILTER_NULL__` on `txt_only`. Cases: tabular then txt (`element_count: 1`), and all tabular (`element_count: 0`). Set each input element's datatype with `filetype`. If that isn't honored on collection elements, use an API test in `test_workflows.py`.
   - The tabular-first case also checks the traced claim: if planning did evaluate the filter, the step would have no `txt_only` collection.
2. **Job cache (P2 2)**: in `test_tools.py` next to the other `use_cached_job` tests, with `@requires_new_history`. Run, rerun with `use_cached_job=True`, then rename the inputs and rerun. Each time compare `copied_from_job_id` and call `_assert_skipped_placeholder`. Share the list setup with the existing API test.
3. **Integration (P2 3)**: run `collection_list_or_nested_list_input` on `txt_only_list`; expect `Nested List` for both identifiers.
4. **Strengthen the API test (P3 2)**.
5. **Drop the `io_dicts` unit test (P3 1)**.

## Red checks for the verifier

Edit in the worktree, one test at a time, and restore after:

- Revert only the `io_dicts` hunk (`2605595f577`): the API test should fail in job preparation. If it doesn't, keep the unit test.
- Disable the placeholder loop in `lib/galaxy/tools/actions/__init__.py`: the workflow and integration tests should fail.

## Out of scope

The PR excludes the first job's filter dropping an output kept by later ones, and downstream tools running on placeholders. No tests suggested for either.
