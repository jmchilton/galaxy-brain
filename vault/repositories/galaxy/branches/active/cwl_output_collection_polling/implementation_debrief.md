# Reading completed CWL collection outputs

Extracted the polling fix from `27b501893af` onto `dev` `7a37cb6d63d`. The conformance runner already waits for its tool job or invocation and jobs before comparing outputs. Each dataset details, content and extra-files lookup would wait for the entire history again. Pass `wait=False` for all three inside `CwlRun.get_output_as_object`. The existing collection lookup already does so.

Keep fetching dataset details. The element summary in `HistoryDatasetAssociation.to_dict()` can omit `created_from_basename`. Replacing details with that summary across the shared CWL converter can silently change the filename. No changes to shared conversion, scheduling or other populator defaults.

## Evidence

- Regression with two files and a mocked Galaxy interactor showed six history waits before and zero after. It verifies original basenames and file sizes using the real dataset populator.
- A separate synthetic run with 9,999 `expression.json` elements counted 19,998 calls to `wait_for_history` before and zero after, with all integers in order both times. Both versions still make 9,999 detail requests. This counts calls, without measuring server latency.
- `pytest test/unit/test_base test/unit/tool_util/test_cwl_util.py` passed all 42 tests on Python 3.12. Ruff, Black, isort and `git diff --check` passed.
