Run via Fable 5.2 (claude-fable-5-2) at low effort.

## Coordinator top-line

I kept the subagent's added wait. Of its two recommendations I did half of one: the forward and reverse names in the pair cell now carry `data-description` attributes, and the test reads them through `forward_name` and `reverse_name` instead of by position. The swap button keeps its icon-class selector, like the link and unlink buttons, because an attribute on it conflicts when the branch merges into `dev`.

Not acted on: a shared helper for uploading the two unmatched FASTA files, which would change two existing tests.

After these changes the swap test and its two manual-pairing siblings passed together (3 passed in 3m54s). The last commit, `597ff8d53f7`, put the swap selector back to the icon class the first passing runs used; it was not rerun locally after that.

`test_build_paired_list_swapped` already met the polish checklist, so the only change is one added wait that closes a possible race after unpairing; two further improvements need files outside this run's edit scope and are left as recommendations.

Scope: the Selenium test and `_assert_pair_in_row` helper added by `ad78f4c2be4` in `lib/galaxy_test/selenium/test_collection_builders.py`, and the `swap_button` / `dataset_names` selectors it added to `navigation.yml`. The edit is uncommitted in the worktree.

## Changed

- Added `row0.unlink_button.wait_for_absent()` after clicking Unpair and before re-pairing. `collection_builder_pair_rows` starts with an immediate `assert_absent` on row 0's unlink button. The test only waited for row 1's link button, which does not prove row 0 has been redrawn as unpaired.

## Checked and left alone

- Selectors: the test has no raw CSS or DOM selectors; everything goes through `collection_builders.list_wizard.row`.
- Sleeps: none. The display assertion retries through `retry_assertion_during_transitions`.
- Screenshots: the test takes `collection_builder_paired_list_swapped` after the swap. It was written during this run's test.
- `swap_button` (`.paired-action-icon.fa-undo`) keys on the FontAwesome icon class, the same way the existing `link_button` and `unlink_button` do. I kept it consistent with its siblings.

## Not done, outside this run's edit scope

- DOM decoration: `dataset_names` matches both `.dataset-name` spans in a row, and the helper tells forward from reverse by position. Marking the forward and reverse spans in `PairedDatasetCellComponent.vue` (for example with `data-description`) would allow separate `forward_name` / `reverse_name` selectors and `wait_for_text`-style assertions without the positional list. The same decoration on the three action buttons would replace the icon-class selectors. This run was limited to the test file, `navigation.yml` and `navigates_galaxy.py`, so the component was not touched.
- Shared upload helper: the three-line upload of `thisdoesnotmatch.fasta` / `becausethenamesarentalike.fasta` plus select now appears in three tests (`manual_matched`, `show_original`, `swapped`). A `_upload_and_select_unmatched_fastas` helper next to `_upload_and_select_sample_fastas` would remove the repetition, but it means editing two existing tests that were outside this run's subject.
- Client refactoring: not applicable, the branch targets `release_26.2`, not `dev`.

## Validation

- `test_build_paired_list_swapped` passed once after the edit (Playwright backend, against the worktree's running servers): 1 passed in 91s.
- `ruff check` and `black --check` pass on the test file.
- Not rerun: the check that the test fails with the fix reverted. The added wait sits after the post-swap assertion, so it does not affect that.
