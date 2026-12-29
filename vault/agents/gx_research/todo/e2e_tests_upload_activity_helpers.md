# Component - E2E Tests - Writing

Update `vault/research/Component - E2E Tests - Writing.md`. Replace its upload guidance with the Upload Activity fluent API (`upload_context()` and the `UsesUploadActivity` mixin in `upload_activity_helpers.py`, under `lib/galaxy_test/selenium/` on `dev` and moving to `lib/galaxy/selenium/` on the `selenium_standalone_package` branch): upload methods, staging, collections, rule import and waiting on hids. The examples and the "File Upload" appendix table use `perform_upload`, `upload_list` and related methods that no longer exist. Leave out the rest of the note.

## Why

The note conflicts with the code: its upload methods are gone and it never mentions `upload_context()`, which most E2E tests need for setup.

## Requested by

- vault/repositories/galaxy/branches/active/selenium_standalone_package/brain_research.md: needed the current upload helper surface to review its move into `galaxy.selenium`.
- vault/repositories/galaxy/branches/active/selenium_upload_history_tests/brain_research.md: adds `stage_local_files` and a row Spaces→Tabs option to these helpers.
