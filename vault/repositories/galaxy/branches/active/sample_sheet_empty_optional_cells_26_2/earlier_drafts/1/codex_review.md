Run via gpt-6.2-sol at high effort.

# Codex review

Two findings. Both describe real behavior, and neither led to a change. Codex's sandbox didn't start, so it read the branch on GitHub at `a6b1b4869ce`, one commit of tests behind, and ran nothing.

## Not acted on

1. **Expressions that only Python can read, such as `(?i)^[a-z]*$`.** *Confirmed, kept.* If such a column is optional and its cell is left alone in a sheet of links, the sheet now stores `null`, where it stored `""` before. Both are valid. The client can't tell whether the server accepts `""` here, and `null` is the value the server never refuses. Sending `""` would be wrong for `(?i)^[a-z]+$`, which is refused today. Validators can only be set in a workflow file. This is a known limit in the implementation debrief.
2. **An Excel cell that holds an empty text rather than nothing.** *Not a defect.* It was refused and is now imported as `null`. That is what the branch is for: the user sees an empty cell in both cases.

<details><summary>The findings as Codex wrote them</summary>

**P1, correctness, `emptyCells.ts` line 32: Link imports replace valid empty text with null for Python regexes.** The client duplicates the server's regex validation with JavaScript's `RegExp`. When JavaScript rejects a pattern that the server supports, `matchesEmptyText` returns `undefined` and the caller treats that as a rejection of empty text. Pasted and uploaded text tables use the server's validator and preserve the empty string for the same column. *Scenario:* an optional string column with the default `""` and the expression `(?i)^[a-z]*$`, left untouched in a list of links. The previous grid submitted `""`. The new grid stores `null`.

**P2, correctness, `sample_sheet_workbook.py` line 256: Excel cells that explicitly store empty text bypass validation.** A missing Excel cell has the value `None`, while a cell that points to an empty shared string can arrive as `""`. The new branch converts that to `None` when the column rejects empty text. *Scenario:* an XLSX with an explicitly stored empty string in an optional column restricted to `case` and `control`. Previously the row was rejected. Now it is imported as `null`.

</details>
