Run via Claude Opus 5.6 at high effort.

# Performance challenges debrief, second round

I found nothing that needs a fix. The new code for the separator takes up to 3 ms for a usual sheet and about 0.2 s for a text file of 10 MB. The slowest text that I tried, with a million blank lines, takes it 0.45 s. This branch has no SQL.

**After this debrief,** the polish changed how the separator is found (`ccf2c4adcc1`). I measured the slowest texts again, with the parser before and after that: 440,000 rows with commas and short rows, and single lines of 10 MB. The times are about the same. Finding the separator takes 0.4 s for the rows, and 0.8 s for a line of 10 million commas, which is slower than the slowest text above.

This debrief is complete in itself. Figures marked "first round" come from the [earlier debrief](earlier_drafts/1/performance_challenges_debrief.md), as their code is unchanged. I measured all others again.

## Parser

CPU time of `parse_workbook`, with two columns besides the link and the identifier. Best of 30 runs for sheets of 100 rows, of 3 for the others. "Refused" means an error message for the user.

| Sheet | Base | Before the rescope | Now |
| --- | --- | --- | --- |
| Tabs, 100 rows | 0.8 ms | 0.8 ms | 0.8 ms |
| Tabs, 100 rows, no header | 0.7 ms | 2.0 ms | 2.0 ms |
| Tabs, 100 rows, some short | Refused | Refused | 1.3 ms |
| Commas, 100 rows | 0.8 ms | 1.7 ms | 1.7 ms |
| Commas, 100 rows, no header | 0.7 ms | 2.8 ms | 2.8 ms |
| Commas, 100 rows, some short | Refused | Refused | 3.4 ms |
| Tabs, 170,000 rows (10 MB) | 640 ms | 657 ms | 678 ms |
| Tabs, 170,000 rows (10 MB), no header | 674 ms | 782 ms | 814 ms |
| Commas, 170,000 rows (10 MB) | 673 ms | 666 ms | 657 ms |
| Commas, 170,000 rows (10 MB), some short | Refused | Refused | 841 ms |
| 1,000 rows with 2,000 empty cells each, no header | 53 ms | 325 ms | 324 ms |
| 1,000,000 blank lines above the header | 1,279 ms | 1,706 ms | 1,704 ms |
| The same, with commas and short rows | Refused | Refused | 1,938 ms |
| Excel, 100 rows | 8.5 ms | 8.3 ms | 8.3 ms |
| Excel, 100 rows, no title for the identifiers | 8.2 ms | 8.3 ms | 8.2 ms |
| Excel, 100 rows, no header (first round) | 8.1 ms | 9.6 ms | not measured again |
| Excel, 20,000 rows, no header (first round) | 1,383 ms | 1,454 ms | not measured again |

Small differences between the columns are noise.

### Finding the separator

This is the time of `_find_dialect` alone. It asks the sniffer up to three times, about the first lines only. A line counts up to 64,000 characters there. Commas or semicolons with short rows need one more read of the whole file.

| Text | Time | Result |
| --- | --- | --- |
| Commas, 10 MB, some short rows | 212 ms | Read |
| Header, then one line of 10 MB with 5,000,000 commas | 223 ms | Refused |
| One line of 10 MB without a separator | 41 ms | Refused |
| One line of 10 MB, only commas and quotes | 34 ms | Refused |
| 10 MB of quotes | 51 ms | Refused |
| Header, then 13,000 cells with an open quote | 56 ms | Refused |

- The second row takes 28 ms without the new read, so the read is most of it. It stops at the first row that is too long.
- The base took 15 s for the line of commas and quotes, and 27 s for a line of 5,000,000 short cells with commas, as it read them as titles. The branch refuses both within 0.25 s.
- Many quotes made the sniffer of older Python versions slow. The versions here (3.10.22, 3.11.18 and 3.12.16) need at most 25 ms for 64,000 characters. I didn't try older ones.
- The peak memory for 10 MB with commas and short rows is 133 MB. The first round measured 119 MB for a usual text of that size.

## Form

`readSampleSheetTable` runs at each change of the text. Writing the table for the parser runs once after a pause of 300 ms. Both block the page.

| Table | Read | Write before the rescope | Write now |
| --- | --- | --- | --- |
| 100 rows | under 10 ms | 1 ms | 1 ms |
| 9 MB with tabs | 0.2 s | 1.1 s | 1.2 s |
| 9 MB with commas | 0.1 s | 0.7 s | 0.7 s |
| 9 MB, half the cells with an open quote | 0.1 s | 0.9 s | 1.5 s |
| 8 MB, an open quote at the top and no other | 0.1 s | 0.9 s | 0.7 s |
| 9 MB of tabs and quotes in turn | 0.3 s | Refused | 1.8 s |
| 5 MB with 100,000 short rows and one line of 1,000 cells | under 0.1 s | Refused | 0.4 s |
| 50 MB with tabs | 1.8 s | Refused after 0.1 s | Refused after 1.8 s |

- **The regular expression is safe.** Its time grows with the length of the text. From an open quote it reads on only to the next quote, so many open quotes don't add up.
- **Short rows are no longer filled up.** One long line can't make a table too large anymore.
- **A table of 50 MB is now written before its size is checked.** This takes as long as reading it, and happens once, for a dataset picked by mistake. A check of the text before that would refuse some tables that are accepted now, such as those with many spaces. So I left it.
- **A single cell with 9 million quotes** still gives the message "Maximum call stack size exceeded", as before. The form isn't stuck.

## Requests

| Action | Requests to `/api/sample_sheet_workbook/parse` |
| --- | --- |
| Paste a table, or pick a dataset, with a header row, or with tabs and values | 1 |
| Type in such a table | 1 for each pause of 300 ms, with the whole table |
| Lists of links, links with names, pairs, and links with commas but no header row | 0 |

- Nothing polls. A test checks that edits without a pause give one request.
- Links with commas but no header row could give a request before the rescope. They don't anymore.
- Tables above 10 MB are refused without a request. This was the fix of the first round, for tables of 50 MB that gave a request of 66 MB.
- The server has no limit of its own in this code, as before.

## How this was measured

- The parser ran in scratch scripts, outside Galaxy, with the code of all three states. Other work ran on the machine, so I compare CPU time. Memory comes from `tracemalloc`.
- The form's figures are single runs of its functions in Node 26, not in a browser. Differences below 20% mean nothing.
- "Now" includes the changes of the [structural review](thermo_nuclear_review.md) in the form's figures. For the parser, I measured a part of the table before them. I ran nine of the texts with both versions, and the times were the same.
- I didn't measure a whole request in a running Galaxy, or the grid with very many rows. The branch doesn't change how the grid draws rows.
- I added no benchmark test, as there was no slow case to guard against.
