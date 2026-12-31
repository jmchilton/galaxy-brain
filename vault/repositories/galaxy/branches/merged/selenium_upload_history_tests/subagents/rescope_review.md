# Re-scope review

The review of the expanded branch at `a8eba127f9d` found nothing blocking and six low-severity points. I fixed two, and the rest are recorded as decisions or left alone.

Acted on:
- **Archive test waits.** The two `_wait_on` calls in `test_archive_current_history` took a `driver` argument `_wait_on` never passes and defaulted to the job-completion wait. They are plain lambdas with `DATABASE_OPERATION` and `UX_TRANSITION` waits.
- **Reading a row option.** The toggle-all test read row checkboxes through a raw navigation target, and `PasteLinksContext._staged_dataset_states` built a throwaway `UploadItem` for the same read. Both use a new `is_row_option_checked(index, option)` on the staging context, which `UploadItem.is_option_checked` delegates to.

Not acted on:
- **Duplicate `restore` action id.** `useHistoryCardActions.ts` gives Restore (deleted) and Unarchive the same id. A subagent checked a deleted, archived history in the Archived tab and saw one button, so the `unarchive` selector is not ambiguous there. Renaming the id is a product change; it is listed for John.
- **Removed `paste_links_row_deferred_*` targets.** They exist on two release branches. Nothing in the repository still uses them, and the stock tour that did is updated. An out-of-tree tour using the old names would break; no alias was added.
- **Three lists of option names** (`UploadRowOption`, `uploadOptionTestIds.ts`, a `navigation.yml` comment), and `UploadRowOption` also naming header options. Left as is; moving the test id stems into `uploadOptionModel.ts` touches product code for no test gain.
- **`extension != "bed"`** in the Auto-decompress test is weak on purpose. The stored file size is the real check.

## Details

Checked and fine, by reading the code:
- Selectors match the markup: `GCheckbox` puts `data-test-id` on the input with `.g-checkbox-label` as its next sibling; `UploadTableOptionsCell` has one root; the archive, card action and progress error targets exist in their components.
- The Vue changes add attributes only. No vitest file needs changing.
- `apply_metadata`, `_set_option`, `toggle_all_option`, `stage_local_files`, `set_file_input` with a list, `navigate_to_histories_activity`, `history_panel_archive`, `navigate_to_archived_histories` and `histories_unarchive` are sound and end on state waits.
- `set_deferred` timing out instead of raising, where the method has no Deferred option, is acceptable.
- The remote files test's `handle_galaxy_config_kwds` calls `super()`, uses the driver's temp directory like `PosixFileSourceSetup`, and keeps the `?` build.
- Each commit uses only what it or an earlier commit introduces.

Not checkable by reading: anything at runtime, and the Selenium backend paths (multi-file `send_keys`, `is_selected` on the header checkbox).
