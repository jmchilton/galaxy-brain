Run via gpt-6.3-astra.

Codex reported six findings; I fixed four, one was already fixed by the test challenge, and one is left as a follow-up.

Codex's sandbox failed locally, so it reviewed the pushed head `fd70665756a` against `dev` `7a37cb6d63d`. It did not see the test challenge or E2E polish commits, and it ran no tests.

Acted on:

- **`resolve_component` on label and text paths** (confirmed). `Label` and `Text` are Targets but had no `resolve_component`, so `resolve_component("tool_form.generate_tour")` raised `AttributeError`. `resolve_component_locator` had the same gap on `dev`. `Target` now has a default that returns itself and raises `KeyError` for a child path. Unit test added.
- **Uploaded hids when the upload targets another history** (confirmed). `start_for_uploaded_hids` counts up from the current history's latest hid, so after `select_target_history` it returned wrong hids. It now raises a clear `AssertionError` in that case, and its docstring says the uploads must target the current history.
- **Uploaded hids for composite uploads** (confirmed). Composite slots never counted as staged items, so the helper always raised "No staged upload items found". A composite upload now counts as one dataset. `test_composite_file_upload` uses `start_and_wait_for_uploaded_hids`, which gives the public method a second caller.
- **Extraction rename helpers repeat `rename_modal_rename`** (confirmed). `extract_workflow_rename_input` and `extract_workflow_rename_output` now click their control and call `rename_modal_rename`. The two `workflow_extract.input_rename_input` / `input_rename_confirm` selectors the branch had added are gone.
- **`test_extract_rename_input` had no decorators** (confirmed, already fixed in the test challenge).

Not acted on:

- **A removed staged item leaves a phantom hid.** `UploadItem.remove` doesn't lower the staged count, so the hid helpers over-count after a removal. True, but no test or caller removes an item and then asks for hids, and fixing it means renumbering the remaining items' rows. Follow-up.
- `extract_workflow_cancel_rename_output` and the test-local `extract_workflow_label_step` still drive the modal themselves: one cancels and the other takes a screenshot mid-flow, which `rename_modal_rename` does neither of.

## API changes affecting galaxy_ui_driver

- `workflow_extract.input_rename_input` and `input_rename_confirm` no longer exist in `navigation.yml`. gxui uses raw locators for these, so nothing breaks; on restack it could call `extract_workflow_rename_input` or `rename_modal_rename("input", …)`.
- `start_for_uploaded_hids` and `start_and_wait_for_uploaded_hids` raise after `select_target_history`. gxui's upload verb should not ask for hids when it sends an upload to another history.

## Checks

- Unit: `test/unit/selenium/test_navigation_components.py`, 11 passed.
- E2E under Playwright, 5 passed in one serial run: `test_composite_file_upload`, `test_target_history_change`, `test_extract_rename_input`, `test_extract_output_star_and_label_creates_workflow_output`, `test_extract_cancel_rename_preserves_star_and_default_label`.
- `ruff` and `black --check` are clean on the touched files. Not run under the Selenium backend (no chromedriver on this host).

<details>
<summary>Codex findings as reported</summary>

1. **P1, `lib/galaxy/navigation/components.py`: resolve_component fails for label and text targets.** `Component.__getattr__` returns `Label` and `Text` instances; both inherit `Target`, but `resolve_component` is defined only on `SelectorTemplate` and `Component`. `load_root_component().resolve_component("tool_form.generate_tour")` raises `AttributeError`; same for `history_panel.new_name`.
2. **P1, `upload_activity_helpers.py`: upload hid helpers use the current history even after selecting another destination.** With five datasets in the current history and an empty target history, `start_for_uploaded_hids()` returns `[6]` although the new dataset has hid 1.
3. **P1, `upload_activity_helpers.py`: composite uploads always fail the staged-item check.** `select_composite` and the `stage_composite_*_slot` methods never increment `_item_count`.
4. **P2, `upload_activity_helpers.py`: removing a staged item leaves a phantom hid.** Stage two files, remove the second, and `start_for_uploaded_hids()` returns `[1, 2]`.
5. **P2, `test_workflow_extraction.py`: the input rename test omits the cat1 prerequisite and history isolation.**
6. **P3, `navigates_galaxy.py`: extraction rename helpers duplicate the existing RenameModal interaction.** `rename_modal_rename` clears the Vue model with an input event, while the extraction helpers use `clear()`.

Coverage note from Codex: partial. Local commands failed during sandbox initialization with a bwrap loopback error, so it reviewed the remote branch snapshot and could not run tests, mypy or a package build.

</details>
