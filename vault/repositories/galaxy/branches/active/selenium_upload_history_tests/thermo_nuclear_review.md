Run via Claude Fable 5.2.

# Thermo-nuclear code quality review

Third hardening round. I changed no code: the review found nothing structural in this round's delta or in a fresh read of the whole branch diff, and what it did find is small, already decided, or would widen the branch.

The full-branch review is round two's, in [earlier_drafts/2/thermo_nuclear_review.md](earlier_drafts/2/thermo_nuclear_review.md), made on the tree of `b490ca61c86`. This round reviewed `git diff b490ca61c86..HEAD` closely (about 40 lines) and read `git diff bdcf3575aba..HEAD` once more in full. No tests were run, because nothing changed. Nothing was pushed.

Not acted on:
- **`method_heading` is two component classes, not a test id.** Decided in this round's polish debrief: a test id would change the shared `BreadcrumbHeading` component for a target that is only hovered.
- **`clear_tooltips` takes a selector string, so both callers pass `target.selector`.** That drops the target's selector type, and would break for an XPath target. It is base code with one earlier caller using the same form. Listed as a scope idea.
- **`test_upload_from_remote_file_source_folder` still calls `self.screenshot` directly.** It is a base test in the file where two new tests use `upload_screenshot_when_startable`. Changing it alters a base test's screenshot for no test on the branch. Listed as a scope idea.
- **`is_row_option_checked` sits between two private target accessors** in `_UploadStaging`, and between two private methods in `BaseUploadContext`. Moving it is cosmetic and would rewrite a leading commit.
- **The two remote-file tests wait differently**: `item.start()` plus `history_panel_wait_for_hid_ok` in the metadata test, `start_and_wait_for_uploaded_hids()` in the deferred one. The deferred test exists to go through the second path, and round two left the same mix in the other files.
- **Everything round two listed as considered** (the option test id map, the `apply_metadata` if-chain, `stage_local_file` and `stage_local_files` sharing two lines, `set_file_input` taking `str | list[str]`, the delegating context methods, file sizes). The delta adds one assertion to `stage_local_files` and does not change the picture for any of them.
- **Selenium backend not run.** The host has no chromedriver.

No product bug found.

## Details

### The delta since round two

1. **`test_upload_from_remote_file_source_deferred`** (`test/integration_selenium/test_upload_activity_remote_files.py`). Seven lines: stage with `{"deferred": True}`, screenshot through the shared helper, `start_and_wait_for_uploaded_hids() == [1]`, then the state and the source URI over the API. It uses helpers and populator calls only. It is the first test through `UrlUploadContext._staged_dataset_states` for a remote file, which is the path round two fixed and could only check with a temporary test. The expected URI `gxfiles://posix_test/a` is written out; the file source id comes from `PosixFileSourceSetup` and the test file already depends on that class's fixtures by name (`"Posix"`, `a`, `subdir1/b`).

2. **`test_paste_links_spaces_to_tabs`** compares a sorted list of `(name, content)` pairs. It is the same shape as `test_upload_files_from_one_selection`'s `(name, extension)` pairs, so the two multi-dataset tests now read alike.

3. **`stage_local_files`** asserts a non-empty list before touching the browser. One line, in the commit that introduced the helper. The message names the helper.

4. **`upload_screenshot_when_startable`** hovers `upload_activity.method_heading` through `clear_tooltips(selector)`. I checked the claim the comment makes. `UploadMethodView.vue` renders `BreadcrumbHeading` with two items once a method is chosen: the upload root, which is a `GLink` with a tooltip, and the method name, which is the only `span.breadcrumb-heading-header-inactive` and has no tooltip, title or hover style. The Start button the helper waits for is in the same view, so the heading is present when the helper hovers it. The helper stays flat: wait, hover, sleep, screenshot. The form `clear_tooltips(target.selector)` matches the one existing caller that passes a target (`navigates_galaxy.py`, the workflow editor's search input).

5. **`progress_error`** is `[data-test-id="upload-file-error"]`. The test id is rendered in one place, `UploadFileRow.vue`, so the dropped `.upload-progress-view` prefix was a layout class in front of an id that was already unique. The name still says where the error shows.

### The whole branch, read again

Nothing structural that round two missed.

- **Size.** `upload_activity_helpers.py` is 1166 lines, 1094 at the base. Two lines more than at round two.
- **Branching.** The delta adds no conditional. The branch as a whole removes more special cases than it adds: the `_current_method_id != "paste-links"` checks and the `getToggleTestId` if-chain are gone, and `apply_metadata` is the one place that walks metadata keys.
- **Layers.** Tests call contexts and items; contexts and items call navigation targets; no test on the branch holds a raw selector. The one class added for behavior, `UrlUploadContext`, mirrors the client's `urlUploadOptionVisibility`, and the new deferred test is its second consumer in practice.
- **Wrappers.** `toggle_all_option`, `is_row_option_checked` and `stage_local_files` on the method contexts only delegate, as every public method of those contexts does.
- **Tests.** Twelve tests, each short, each asserting its result over the API as well as in the page. `_archive_non_current_history` is the only test-local helper and has two callers.

### Scope ideas, not implemented

- **`clear_tooltips` taking a target** (or a `Target | str`), so callers stop reaching for `.selector`. Base code in `navigates_galaxy.py`, two callers.
- **The shared screenshot helper in `test_upload_from_remote_file_source_folder`**, and in any other base test that screenshots a staged upload table directly.
- Still open from round two: the test id stem as a field of `UploadOptionDefinition`; a wait at the end of `set_advanced_mode`; splitting `upload_activity_helpers.py`.

### Checks

- No browser test, server action, vitest or client build was run in this pass.
- `ruff check`, `black --check` and `isort --check` pass on the Python each of the twenty commits touches, as recorded in [baseline_refactor.md](baseline_refactor.md).
- The working tree is clean and on the branch head. I started and stopped no process.
