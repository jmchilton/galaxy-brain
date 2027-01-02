Run via Opus 5.6 at medium effort.

# Polish E2E tests debrief

No changes: the one browser test, `test_beta_upload_list_keeps_files_with_the_same_name`, already follows the E2E guide. It was read, not run again.

- **Selectors:** the test has none of its own. The preview has a `data-test-id` and a `data-name`, used through `beta_upload.numbered_list_file` in `navigation.yml`.
- **Shared code:** it stages and renames files with the existing `UsesUploadActivity` helpers, and uses the file's own helpers for the collection settings and the start button. Writing the three files is only needed here.
- **Waits:** no sleeps. Waiting for `quant_2.sf` also shows that all three files are in the form before one is renamed.
- **Screenshot:** one, of the preview after the rename.

The older tests in the file navigate and paste links with their own helpers, which overlap with `UsesUploadActivity`. That was left alone, as it isn't part of this fix.
