Run via gpt-6.2-sol at high effort.

# Codex review

Two findings, both true and both known. Neither led to a change. This is the review after the expansion. Codex's sandbox didn't start, so it read the branch on GitHub at `3b7337d6770` and ran nothing.

## Not acted on

1. **A small table with a short row is refused before this code is reached.** *Confirmed, left to another branch.* Galaxy can't find the separator of a small table if its rows differ in length, and says "Could not determine delimiter". `sample_sheet_table_headers_26_2` fixes that. Until both are merged, short rows are mostly read in larger tables only.
2. **Expressions that only Python can read, such as `(?i)^$`.** *Confirmed, kept.* In the sheet, an empty optional cell is then stored as `null`, where it was `""` before. The client can't tell whether the server accepts `""` for it, and `null` is never refused. The [first review](earlier_drafts/1/codex_review.md) had this finding too.

Its other finding in the first review was about Excel cells that hold an empty text. They are read as empty, which is intended.

<details><summary>The findings as Codex wrote them</summary>

**P1, correctness, `workbook_util.py` line 248: Short text tables can fail before missing optional cells are filled.** The workbook reader requires `csv.Sniffer` to infer the delimiter before `_match_rows_to_column_types` can fill missing optional cells. With a header and one shorter row, the delimiter counts disagree and sniffing fails. *Scenario:* `URI⇥Element identifier⇥Replicate` and then `https://example.org/a.fq⇥a`, with Replicate as an optional integer.

**P1, reuse, `emptyCells.ts` line 34: The grid can change valid empty strings to null.** The client duplicates the empty-string validity decision already provided by `validate_column_value` using JavaScript's regex engine. When JavaScript cannot compile a valid server expression, the client treats the empty string as invalid. *Scenario:* an optional string column with the expression `(?i)^$` in a list of links, with the cell untouched. The old grid stored `""`, the new grid sends `null`, and an uploaded TSV still stores `""`.

</details>
