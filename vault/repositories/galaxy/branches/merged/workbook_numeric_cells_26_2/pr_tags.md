- `kind/bug` — an `.xlsx` workbook with numeric sample names was refused while the same table imported as a TSV.
- `area/dataset-collections` — the sample sheet and fetch workbook parsers build collections.
- `area/upload` — workbook import is a data fetch path.

The labeler also adds `area/tool-framework` (for `lib/galaxy/tools/fetch/workbooks.py`), `area/testing` and `area/testing/api`. Drop them: nothing in the tool framework changes, and the tests only cover the fix.
