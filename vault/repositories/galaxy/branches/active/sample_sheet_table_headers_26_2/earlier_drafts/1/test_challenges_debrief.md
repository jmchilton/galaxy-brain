Run via Claude Opus 5.6 at medium effort.

# Test challenges debrief

The tests were mostly sound. I fixed two that didn't prove the change, closed one gap, and added no new test. The changes are in `14597e62299`.

## What changed

| Test | Change | Why |
| --- | --- | --- |
| `test_ignores_case_and_spaces_around_names` | Dropped. Its titles are in the baseline test now, renamed to `test_parse_reads_freely_worded_titles` | Such tables loaded before too. On the old code it only failed because a field didn't exist yet |
| `test_skips_blank_rows_at_the_top` | Its unused cell is now `info`, the title of a known column. It also checks when `missing_header_row` is set | No test failed when the first sample was read as titles of extra columns |
| "shows why a table was refused" (wizard) | Pastes a table without a header row, and expects a message that only the server gives | It passed on the old client, which had the same message of its own. The dataset test still covers a refused header row |
| `_condition_payload` | Removed | `_parse_samples` does the same |

## Proof that the tests fail without the change

I ran the new tests on the old parser and the old client (`6452a70cad8`), and then broke the new code in 19 places, one at a time. Everything is restored.

- **Parser:** every new test fails at its own assertion on the old code. One variant passes there: an Excel table with a blank first row and no header. The old parser dropped the first row, which happened to be the blank one.
- **Wizard and grid:** five wizard tests and both grid tests fail on the old client, at the line that looks for the message, the request or the rows.
- **"does not continue with a header row alone"** passes on the old client. It replaces a test of the removed `checkPastedHeader`, and fails if the new check is taken out. I kept it.
- **`sampleSheetTable.test.ts`** tests functions that are new or changed, so I proved it by breaking them: quoting, filling up short rows, and each way to read a table.
- **Breaking the new code:** each of the 19 changes now makes at least one test fail. Before, reading extra columns from the first sample went unnoticed.
- **Browser tests, by reasoning only:** the old client shows no message for a table without a header row, so `test_pasted_table` fails there. The old client takes a dataset's header row for a sample, so `test_dataset_with_header_row` can't get the three expected samples.

## Tests I decided against

- **API test for refused uploads.** The parser raises `RequestParameterInvalidException`, which Galaxy turns into status 400 for every route. Existing API tests show that both routes reach the parser, and the unit tests cover the refusal in both parser functions. The browser test gets a real refusal from the server for the first route.
- **Browser test of an upload.** Uploads, pasted tables and datasets use the same route, parser and grid. The branch doesn't change the upload step, and component tests cover its error message. An upload test would add about 80 seconds and only repeat this.

## Checks

The changed Python file (94 tests) and the client tests of the sample sheet wizard, grid and table functions (85 tests) pass. I didn't run the browser tests, as neither they nor the code changed.
