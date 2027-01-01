Run via Claude Opus 5.6 at high effort.

# Polish E2E tests debrief

The three new browser tests share more of their steps, one check that could not fail was replaced, and all seven sample sheet browser tests pass.

Commit: `da469e9d874`, on top of `9196dbcb435`. No change to the implementation.

## Changed

- **Refused import:** the test checked that the message about a created collection was absent. That message only comes at the end of an import, so it would have been absent anyway. The test now checks that the sheet is still there, which an import takes away.
- **Renaming a row:** the helper no longer clears the cell before typing. The editor opens with its text selected, so typing replaces it. Selenium's `clear()` takes the focus away, which would break the test once the open 26.2 branch `fetch_import_failures_26_2` closes cells that lose focus.
- **Uploading a sheet:** the selector matched two file inputs on the page. It now matches only the one of the upload step.
- **Import step:** clicking **Import** and waiting for the result was written three times. It is one helper now.
- **Reading the sheet:** the check retries for a moment while the sheet is being drawn.
- **Screenshot:** added one of an uploaded sheet. The other two tests already had one each.

## Looked at and left

- **Selectors and sleeps:** the tests use only `navigation.yml`, and add no sleeps.
- **Class names of messages:** the `toast` selector uses them, as 25.1 has no better hook. 26.2 has one, and its version should win in the merge.
- **The older ChIP-seq test** opens the form with similar steps, but takes screenshots between them. It was not changed.

## Results

Run with Selenium and Chrome on the built client, in one run: 7 passed.

- `test_workflow_run_inputs.py`, all 4 tests
- `test_workflow_run.py`: `test_collection_input_sample_sheet_chipseq_example_from_uris` and `test_collection_input_sample_sheet_chipseq_example_from_list_pairs`
- `test_workflow_editor.py`: `test_collection_input_sample_sheet_chipseq_example`

The client was not rebuilt, as only tests read `navigation.yml`. Black and ruff pass. The accessibility check at the end of each test was switched off in this run.
