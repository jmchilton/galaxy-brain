Run via Claude Fable 5.2 at default effort.

Screenshots successfully obtained.

Nine screenshots, all taken by the branch's own tests, recorded under Playwright (headless, 1280x1000) on head `7ee9099e5df`. One test changed to get a good one: the error report test now scrolls the Issue Report form into view before `dataset_error_report_form`, which had shown the top of the error page with the form cut off below the fold. The branch's client changes are ids and classes only, so no existing test's screenshot changes.

## Screenshots

- `dataset_edit_change_datatype.png`: `test_dataset.py::test_history_dataset_change_datatype`. The Datatypes tab after Save, with the "Changed the type to bed." alert, "bed" in the New Type select and "format bed" in the dataset header.
- `dataset_edit_convert_datatype.png`: `test_dataset.py::test_history_dataset_convert_datatype`. The Datatypes tab after Create Dataset, with the conversion-queued alert, "csv (using 'Convert tabular to CSV')" selected, and the converted dataset as hid 2, ok, in the history panel.
- `datasets_list.png`: `test_datasets_list.py::test_datasets_list_spans_histories`. The Datasets list with `second.txt` and `first.txt`, each with its history's name, newest first.
- `datasets_list_row_selected.png`: `test_datasets_list.py::test_datasets_list_delete_selected`. `doomed.txt` checked, the header checkbox indeterminate, and Copy Selected (1) and Delete Selected (1) in the footer.
- `datasets_list_row_deleted.png`: same test. Only `kept.txt` left, nothing selected, no bulk buttons, no loading overlay, and the "Deleted 1 dataset." toast.
- `datasets_list_copied.png`: `test_datasets_list.py::test_datasets_list_copy_selected`. Three rows: the copy in "target history" first, then `left.txt` and the original in "source history". No overlay, and the "Copied 1 item to target history." toast.
- `datasets_list_history_link.png`: `test_datasets_list.py::test_datasets_list_history_link`. The history panel switched to "linked history" with `hid:1` in its search box and only `1: linked.txt` listed. The list is still open beside it, with the clicked link's tooltip showing.
- `dataset_error_report_form.png`: `test_dataset_error_report.py::test_report_error_from_history_item`. The Error tab scrolled to the Issue Report form: the user's email, the empty message box and the Report button, with the job messages and tool stderr above it.
- `dataset_error_report_sent.png`: same test. The form replaced by "Your error report has been sent".

## Notes

- **The toast in `datasets_list_copied` is caught sliding in.** In one of two runs it was a few pixels short of its resting place and overlapped the pagination buttons. Its text is readable in both. I left it: there is no toast selector on the branch to wait on.
- **The "Dataset Error Report" heading is hidden in `dataset_error_report_sent`.** Once the form is replaced by the alert, the page is only about 23px taller than the panel, and it stays scrolled to the bottom, which puts the heading under the tab bar. The descender of its "p" shows as a dot below the tabs. This is what a user sees after sending, so I left it.
- **The history link's tooltip stays up** in `datasets_list_history_link` because the pointer is still on the link the test clicked.

## Test change

`test/integration_selenium/test_dataset_error_report.py`, squashed into the error report commit (now `90473251efa`):

```python
# The Issue Report form sits below the fold.
self.scroll_into_view(self.components.email_report._.wait_for_visible())
self.screenshot("dataset_error_report_form")
```

The autosquash had no conflicts, and the tree after it is identical to the tree before it. The branch is still 11 commits on `395f2e4ecab`, head `7ee9099e5df` (was `51b9ad583eb`). The branch's client files were touched after the rebase. Nothing was pushed.

## Runs

All Playwright, headless, one process at a time.

| Test | Result |
|---|---|
| `test_dataset.py::TestDataset::test_history_dataset_copy_link` | passed |
| `test_dataset.py::TestDataset::test_history_dataset_change_datatype` | passed |
| `test_dataset.py::TestDataset::test_history_dataset_convert_datatype` | passed |
| `test_datasets_list.py::TestDatasetsList::test_datasets_list_spans_histories` | passed |
| `test_datasets_list.py::TestDatasetsList::test_datasets_list_delete_selected` | passed |
| `test_datasets_list.py::TestDatasetsList::test_datasets_list_copy_selected` | passed |
| `test_datasets_list.py::TestDatasetsList::test_datasets_list_history_link` | passed |
| `test_history_dataset_state.py::TestHistoryDatasetState::test_dataset_details_tool_logs` | passed |
| `test_history_related_filter.py::TestHistoryRelatedFilter::test_history_related_filter` | passed |
| `test_history_related_filter.py::TestHistoryRelatedFilter::test_history_related_filter_copied_history` | passed |
| `test_history_panel.py::TestHistoryPanel::test_history_panel_switch_history` | passed |
| `test_upload_activity.py::TestUploadActivity::test_target_history_change` | passed |
| `test/integration_selenium/test_dataset_error_report.py` (own Galaxy on :8190, Vite :5280) | passed |

- The first twelve ran together on `7ee9099e5df` after the rebase: 12 passed in 364s. They also passed on the earlier head `51b9ad583eb`.
- The integration test passed in 54s on the working tree holding the scroll change, just before it was squashed. That tree is identical to `7ee9099e5df`'s, so it was not run again after the rebase. It also passed before the change.
- The last two tests in the table are `dev` tests that call `history_selector_modal_select`, the helper the branch extracted.
- `ruff` and `black --check` pass on the changed test file.
