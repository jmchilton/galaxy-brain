Run via Opus 5.6 at medium effort.

# Performance challenges debrief

One real problem, in the client, and it is fixed: pasted tables and datasets had no size limit before they were sent to the parser. The parser itself costs about 1 ms more for a usual sheet. This branch has no SQL.

## Fixed: tables far larger than a sample sheet

**Dataset As Table** now sends its content to the server. Any dataset whose first cell isn't a link counts as a table with a header row, so picking a large VCF or FASTA file by mistake sent all of it. Uploads have a limit of 10 MB in the form, but pasted tables and datasets had none.

The form also fills up short rows to the width of the longest one. One long line in a large table was enough to run out of memory.

| Table | Before | Now |
| --- | --- | --- |
| 50 MB with a header row | 12 s of blocked page to encode it, and a request of 66 MB | Refused without a request |
| 7 MB with 100,000 short rows and one line of 1,000 cells | Out of memory at 2 GB in Node | Refused without a request |

- Both are now held to the 10 MB of uploads, counted after short rows are filled up. The form says "The table is too large for a sample sheet. It exceeds the 10MB limit."
- The limit is one constant, `MAX_WORKBOOK_SIZE` in `useWorkbooks.ts`, which uploads use too.
- An error while the form encodes a table is now shown. Before, the form stayed busy forever. This could happen with a cell of 9 MB that starts with a quote.
- The limit counts characters, so a table with many non-English letters can be somewhat larger in bytes.
- The server has no limit of its own in this code, as before.

Two new tests cover the limit. Both fail without it.

## Requests

| Action | Requests to `/api/sample_sheet_workbook/parse` |
| --- | --- |
| Paste a table, or pick a dataset, with a header row or values | 1 |
| Type in such a table | 1 for each pause of 300 ms, with the whole table |
| Lists of links, links with names, and pairs | 0 |

A new test checks that edits without a pause give one request. Nothing polls. A table of 100 rows is about 9 kB in the request, and the parser needs 1 to 2 ms for it, so typing isn't a concern. A request that is already on its way isn't cancelled when the text changes; its answer is ignored.

A table of almost 10 MB gives a request of 13 MB and blocks the page for about 1.5 s. That is 140,000 samples, so I left it.

## Parser

CPU time of `parse_workbook`, the best of 7 runs (50 for the sheets of 100 rows), with two columns besides the link and the identifier.

| Sheet | Base | Branch |
| --- | --- | --- |
| Text, 100 rows, header | 0.8 ms | 0.9 ms |
| Text, 100 rows, no header | 0.8 ms | 2.1 ms |
| Excel, 100 rows, header | 8.1 ms | 8.3 ms |
| Excel, 100 rows, no header | 8.1 ms | 9.6 ms |
| Text, 140,000 rows (9.8 MB), header | 590 ms | 618 ms |
| Text, 140,000 rows (9.8 MB), no header | 588 ms | 714 ms |
| Excel, 20,000 rows, no header | 1,383 ms | 1,454 ms |
| Text, 1,000 rows with 2,000 empty cells each, no header | 50 ms | 322 ms |
| Text, 1,000,000 blank lines above the header | 1,223 ms | 1,690 ms |

- Peak memory is the same in all cases measured, such as 119 MB for the text of 9.8 MB.
- An Excel sheet with one cell in its very last row and column still takes 3 ms. The new code reads only the cells that exist.
- The number of the first row is worked out once for each sheet.
- The instruction texts are worked out once for each sheet without a header row, and never for one with a header row. This takes about 1 ms, most of the extra time for a usual sheet.
- Unused cells are looked for only in sheets without a header row. The search stops at the first one, so only a sheet with none is read a second time.

I changed nothing here. Nobody would notice the difference.

## How this was measured

- The parser ran in scratch scripts, outside Galaxy, with the code of the base and of the branch. The machine was busy with other work, so I compare CPU time. The memory figures come from `tracemalloc`.
- The client's figures come from its own functions in Node 22, not from a browser. The last commit before mine, which reads tables with commas, splits the text once more. That adds little, but I didn't measure it.
- I didn't measure the whole request in a running Galaxy, or how the grid copes with very many rows. The grid isn't changed by this branch.
- The client tests and lint of the files concerned pass. The type check of the client has no result: it ran out of memory with Node's default heap, and the machine wasn't free for a second run.
