Run via Claude Opus 5.6 at medium effort.

- [x] What does the user see when it fails? The form doesn't go on and says which column is wrong, for example 'Column 3 of the header row is "Batch", expected "Condition".', followed by the right order.
<details>

- **The header row lacks columns:** "The header row has 3 columns, expected at least 4", with the names of all columns.
- **No header row:** the table is accepted. A note above the sheet says in which order the columns were read, and asks the user to check the values. It becomes a warning if there are cells after the sheet's columns, as these aren't used.
- **Pairs without a header row, and no link in the second column:** the message names the text that isn't a link, and the column.
- **Only a header row:** a pasted table or dataset gives "The table has a header row but no rows of data."
- **More than 10 MB:** a message says that the table is too large. Nothing is sent to the server.
- **A text file whose separator can't be found:** "Could not determine delimiter", as before. This message doesn't say what to do.
- **No message:** a pasted table or dataset with commas, no spaces and no header row. Each line becomes one link, as before. This shows in the sheet, and the help for pasted tables says to use tabs.
</details>

- [x] Is the diff free of unrelated or stale generated changes? Yes!

- [x] Are unit tests not just testing the literal implementation? Yes, they give the parser and the form whole tables, and check the samples or messages that come out.
<details>

- **Parser:** the tests of the header row run with text and with Excel files. They compare all values of the samples, and the messages.
- **Form:** `SampleSheetWizard.test.ts` mounts the form, pastes a table or picks a dataset, and checks what the sheet gets. The server's answers are fake.
- **Closest to the code:** `sampleSheetTable.test.ts` checks which of three ways a table takes through the form, and the exact text that is sent to the parser.
- **Both sides together:** two browser tests import samples from a pasted table and from a dataset, and check the stored values.
</details>

- [x] Are baseline tests in their own leading commits (if applicable)? Yes, the first commit, `1d3049bd6d1`, has only tests of tables that already worked.
<details>

It has one parser test and three form tests. I ran the table of the parser test through the parser of `release_26.2`, and it gives the expected sample. The form tests pass on the first commit, which has the client code of `release_26.2`.

Later, the parser test was replaced by a stricter one, which also has an empty title, capitals and spaces (`14597e62299`). The three form tests still expect the same.
</details>

- [x] Are the comments free of excess archeology? Yes.

- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A

- [x] Which existing workflows change behavior (if any)? None: saved workflows and their runs are the same, and only reading a table for a sample sheet changes, in the form and in the API.
<details>

**Refused now, but imported correctly before:**

- An uploaded table with another name for one of the sheet's own columns, such as `Group` for `Condition`. Pasted tables already had this rule.
- An uploaded table whose header row lacks the last columns, even optional ones. So templates from before a column was added to the workflow's sheet are refused.

**Accepted now, with all values:**

- Tables without a header row. Before, they lost the first sample or all values.
- Datasets with a header row. Before, the header became a sample.
- More text files: with short rows, blank rows at the top, or commas in the cells of a table with tabs. The rule-based import reads these too, as it shares this code.
</details>

- [x] Who hits this in practice and what is the evidence? Anyone who moves a column in the spreadsheet or leaves out the header row; it was reproduced in a browser, but we know of no user report.
<details>

- **Evidence:** on 26.2 and `dev`, an upload with two columns in another order stored swapped values, and Galaxy said that the import worked. Without the header row, one of three samples was lost. The parser does the same in 25.1, 26.0 and 26.1.
- **No report:** I searched Galaxy's issues for sample sheets and found none about this.
- **Why there may be none:** Galaxy gives no message, so a user may not notice.
- **Galaxy's own template** is safe unless the user changes its columns, or the workflow's columns change after the download.
</details>

- [x] Were simpler or existing approaches considered? If yes, describe which and why they weren't pursued. If no, why not? Yes, four; each misses some sources of tables, refuses complete tables, or needs more rules.
<details>

- **Check uploads in the browser,** with the check that pasted tables had: the browser doesn't read Excel files, and API clients would still get swapped values. The branch extends that check's rule to the parser instead.
- **Fix only uploads:** about half the code. Pasted tables and datasets without a header row would still lose all their values.
- **Refuse every table without a header row:** the safest. But it refuses tables that are complete and in the right order.
- **Sort the columns by their names:** friendlier. But links and identifiers can have any title, so their order would still matter. It can be added later.
</details>
