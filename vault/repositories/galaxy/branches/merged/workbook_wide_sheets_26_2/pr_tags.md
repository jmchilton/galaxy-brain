- `kind/bug` — a 100 KB workbook cost hundreds of MB to parse because every row was held as wide as the sheet.
- `area/performance` — the change is to memory and time, not to what is parsed.
- `area/dataset-collections` — the sample sheet and fetch workbook parsers build collections.
- `area/upload` — workbook import is a data fetch path.

The labeler also adds `area/tool-framework` (for `lib/galaxy/tools/fetch/workbooks.py`) and `area/testing`. Drop them: nothing in the tool framework changes, and the tests only cover the fix.
