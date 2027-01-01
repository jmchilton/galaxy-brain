# Test challenges debrief

Run via Opus 5.6 at high effort. Covers the 4 commits after "Link a workflow run to the rerun of a failed job"; the [earlier debrief](earlier_drafts/1/test_challenges_debrief.md) covers the first 8. The commits were [put in another order](baseline_refactor.md) afterwards.

**Every new API test now fails without the code it tests, at its own assertion.** I added one test, extended two, merged two into one and dropped four unit tests. The branch also has a new fix from the codex review, with a test case.

## Changed

- **Added `test_rerun_in_other_history_shows_its_output_collections`.** Nothing tested that the new collections stay visible if the rerun is in another history.
- **`test_only_owner_is_offered_to_resume_dependencies`** also asks as a second anonymous user. Without that, two anonymous users could have been taken for the same one.
- **Fix: a rerun with the same elements in another order** kept the old order. `test_rerun_with_other_input_replaces_whole_output_collection` has this case now.
- **Dropped the new tests in `ToolForm.test.js`.** Three pass without the branch. The fourth, the title of the new option, is checked in the browser test.
- **`historyItemsStore.test.ts`:** merged "shows the original above an item converted from it" into the test for updated items. Alone, it isn't about anything the branch changes.
- **Skip decorators** for `detect_errors_aggressive`, where a test uses it.

## Do the tests fail without the code?

Two server runs with several small mutations each, and one run for the added test.

| Test | Mutation | Fails at |
| --- | --- | --- |
| `test_rerun_output_has_place_of_failed_output` | new dataset keeps its own number | number of the dataset |
| | failed dataset not hidden | visible items |
| `test_rerun_in_other_history_leaves_failed_output` | no check for another history | visible items of the first history |
| | outputs hidden in the other history | visible items of the other history |
| `test_rerun_in_other_history_shows_its_output_collections` | collections compared by name only | visible items of the other history |
| `test_rerun_replaces_elements_of_all_output_collections` | the wrong collections are hidden | visible items |
| `test_rerun_with_other_input_replaces_whole_output_collection` | old condition: only take the new collection if it waits for elements | second run, other elements |
| | compare the number of elements, not their identifiers | last run, other order |
| `test_rerun_without_output_collection_leaves_it` | collection gets the new job | job of the collection |
| | the wrong collections are hidden | visible items |
| `test_only_owner_is_offered_to_resume_dependencies` | form doesn't check the owner | first anonymous user |
| | session ignored in `Job.is_owned_by` | second anonymous user |
| `test_rerun_of_failed_last_step` | `Job.remappable` without workflow steps | offer in the form |
| | failed dataset not hidden | visible items |
| `test_workflow_follows_cached_rerun_that_discovered_collection_elements` | old condition, as above | states of the elements |

`test_workflow_follows_rerun_that_discovers_collection_elements` passed under both sets. The earlier debrief shows that it fails without the fix.

**Client:** with the old `history.utilities.js`, all 4 tests for items with the same number fail.

**Without mutations:** all 10 API tests pass. mypy finds nothing in the changed files, and black and ruff pass.

## Added after the scope evaluation

- **`test_rerun_of_mapped_over_job_shows_additional_output`:** without the fix, the additional output stays hidden.
- **`test_failed_mapped_over_job_without_outputs_is_remappable`** (unit test): without the fix, the option isn't offered.

## Not covered

- **A failed job that discovers the elements of a flat list.** The tests only have a nested one. The check that the old collection isn't empty matters for the flat one. No test tool fits.
- **Jobs that wait for an element of a collection that the rerun then replaces as a whole.** The code handles them, but no test would notice if it didn't.
- **The new tooltip "Show hidden items with the same number".**
