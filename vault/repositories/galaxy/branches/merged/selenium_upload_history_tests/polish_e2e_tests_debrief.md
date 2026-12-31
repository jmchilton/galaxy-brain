Run via Claude Fable 5.2.

# Polish E2E tests debrief

Third hardening round: the staged-table screenshot helper now rests the pointer on the upload view's heading instead of the centre of the page, and the upload error target matches its test id alone.

This round covered only the new test, `test_upload_from_remote_file_source_deferred`, this round's changes to existing tests and helpers, and the effect of the screenshot helper change on every test that calls it. The polish of the other eleven tests is in [earlier_drafts/2/polish_e2e_tests_debrief.md](earlier_drafts/2/polish_e2e_tests_debrief.md) and still applies.

All nine tests that call the helper, and the two other tests this round touched, pass under Playwright on the final head, `fe0f2c577c3` (20 commits). Their screenshots are free of tooltips. Nothing was pushed.

Acted on:
- **Tooltip clearing in `upload_screenshot_when_startable`.** It called `clear_tooltips()`, which hovers the centre of `#center`. That is the upload view itself, and with about five or more staged rows the centre lands on a row, where the name input, the selects and the option checkboxes all carry hover tooltips. The helper now hovers a new target, `upload_activity.method_heading`, and then waits for tooltips to be gone as before.
- **`upload_activity.progress_error`.** It was `.upload-progress-view [data-test-id="upload-file-error"]`. The test id is only rendered by `UploadFileRow.vue`, which is only used inside the progress view, so the layout-class prefix added nothing. The target is now the test id alone.

Not acted on:
- **`hover_away()` instead of a fixed target.** It was the suggested fix, but it is not inert here. See "Why not `hover_away()`".
- **A test id on the heading.** `method_heading` matches `.upload-method-view .breadcrumb-heading-header-inactive`, two component classes. Adding a test id would mean changing the shared `BreadcrumbHeading` component for a target that is only hovered, never read.
- **The one-second `UX_RENDER` sleep in the helper.** Already decided: it was moved from an existing test helper, has its comment, and stays.
- **Staged table scrolled sideways in screenshots.** Unchanged from round two; see that debrief's "Observations".
- **Selenium backend not run.** The host has no chromedriver.

No product bug found.

## Details

### The new test

`test_upload_from_remote_file_source_deferred` (commit `3914a9812df`) uses only upload helpers and populator calls: no raw selectors, no sleeps of its own. It captures `upload_remote_files_deferred_staged` through the shared helper before starting. The source-URI assertion added this round is described in the test challenges debrief.

### The screenshot helper

`lib/galaxy/selenium/upload_activity_helpers.py`, in commit `1a65d962b9f` ("Share the upload screenshot helper through UsesUploadActivity"), with the new target in the same commit:

```yaml
# the current method's name in the upload view's heading: plain text, with no tooltip or hover style
method_heading: '.upload-method-view .breadcrumb-heading-header-inactive'
```

```python
self.clear_tooltips(self.components.upload_activity.method_heading.selector)
```

`clear_tooltips` already takes a selector to hover; the workflow editor helpers pass it their search input for the same reason. The heading's current-method name is a plain `<span>` in `BreadcrumbHeading.vue`. It has no `v-g-tooltip`, no `title` and no hover style, and it sits in the fixed header above the scrolling table, so hovering it cannot raise a tooltip or change the picture however many rows are staged. The Start button the helper waits for is in the same `UploadMethodView`, so the heading is always there when the helper runs.

### Why not `hover_away()`

`hover_away()` moves the pointer 100 pixels down and right of the element it is on (Selenium: from the pointer; Playwright: from the hovered element's bottom-right corner). In the staged table that is not a safe place. From a row's Reference select it lands about two rows lower in the Upload Settings column, on another row's option checkbox once there are a few rows, and those checkboxes have tooltips. From the header's Deferred checkbox it lands in the history panel. Where it ends up depends on the last control clicked and on the number of rows, which is the fault being fixed.

### Screenshots checked

Taken with `GALAXY_TEST_SCREENSHOTS_DIRECTORY` set, and each one looked at. None shows a tooltip, and the Start button is in its enabled color in all of them.

| Test | Screenshot |
|---|---|
| `test_paste_content_without_posix_lines` | `upload_activity_paste_content_advanced_options` |
| `test_paste_content_spaces_to_tabs` | `upload_activity_paste_content_spaces_to_tabs` |
| `test_paste_links_toggle_all_deferred` | `upload_activity_paste_links_all_deferred` |
| `test_upload_from_data_library` | `upload_activity_data_library_staged` |
| `test_upload_list_from_data_library_to_target_history` | `upload_activity_data_library_target_history_staged` |
| `test_upload_files_from_one_selection` | `upload_local_files_one_selection_staged` |
| `test_upload_without_auto_decompress` | `upload_local_file_auto_decompress_off` |
| `test_upload_from_remote_file_source_with_metadata` | `upload_remote_files_metadata_staged` |
| `test_upload_from_remote_file_source_deferred` | `upload_remote_files_deferred_staged` |

The Spaces→Tabs and toggle-all screenshots are the two that showed a tooltip before round two; both are still clean. `user_activation_inactive_upload`, from `test_inactive_user_cannot_upload`, still shows the "Action requires account activation." error row that the simplified `progress_error` target reads.

The helper also waits for `.g-tooltip-d` to be absent before the screenshot, so a passing run means no tooltip was in the DOM at that moment.

### `progress_error`

`client/src/utils/navigation/navigation.yml`, in commit `9291c2cb3ad`, which introduced the target:

```yaml
progress_error: '[data-test-id="upload-file-error"]'
```

No existing target was renamed or removed, and nothing outside `test_user_activation.py` references it, so stock tours are unaffected. The regular servers were stopped and started again by the integration runs after the change and Galaxy came up each time.

### Runs on the final tree

Playwright, one browser process at a time.

- Regular servers: the two `test_upload_activity.py` paste-content tests, `test_paste_links_spaces_to_tabs`, `test_paste_links_toggle_all_deferred`, the two data library tests and the two `test_uploads.py` tests: 8 passed.
- Own Galaxy: all of `test_upload_activity_remote_files.py` and `test_user_activation.py`: 7 passed.

These runs were made on the working tree before it was squashed into the commits; `git diff` between that tree and the final head is empty. `ruff`, `black` and `isort` pass on the changed Python and `prettier` passes on `navigation.yml`.
