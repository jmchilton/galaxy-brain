Run via Claude Opus at high effort, on `0fade72afca`. It ran the base's and the branch's parser side by side, and the client's table functions in Node with their output fed to both. I acted on seven of its eight findings in the commit after that.

**Not acted on:** a header separated by spaces, with a comma in a freely worded title (`URI,link id Condition`), is refused now and worked before (finding 8). The message shows the columns that Galaxy found.

After the fixes I ran its cases again, and 12,000 generated tables through both parsers and both import forms. Every table that the base reads correctly is still read correctly.

<details><summary>The review</summary>

### Should fix

1. **Lists of links with commas were cut at the commas,** if every link had at least as many as the sheet has columns. UniProt's links look like this. *Fixed:* the form only sends a comma-separated table to the parser if it has a header row. Without one, commas can't be told from commas in links, so they stay part of the link, as before this branch.
2. **Pasted cells with a line break** gave an extra sample and lost values. *Fixed:* a quoted cell stays whole. This now also works without a header row, which it never did.
3. **Rows longer than the header** were shifted when the first line decided about the separator, such as `Smith, J` without quotes. *Fixed:* such a file is refused, as before.

### Smaller

4. **A comma in a title was taken for the separator** in a file with semicolons and short rows. *Fixed:* the separator that the first line has most often counts.
5. **Semicolons with decimal commas,** without a header row, were split at the commas. *Fixed* for uploads. The base had this too.
6. **Tab-separated uploads with short rows** could still be split at commas. *Fixed:* if the first line's first separator is a tab, tabs it is.
7. **Spaces after commas** became part of the values beside a short row. *Fixed.*
8. **A space-separated paste** with a comma in a title is refused.

Checked without a finding: untitled columns, templates of all three kinds with commas, tabs and semicolons, Excel files in the rule-based import, races in `useSampleSheetTable.ts`, and the size limit.

</details>
