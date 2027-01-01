Run via gpt-6.2-sol at high effort.

# Codex review

Codex made seven findings about `cde60edca14`. Three are fixed. Four are left as they are, with reasons.

**How it ran.** As in the earlier rounds, Codex got the diff, the complete changed files and the code around them as input, because its command sandbox doesn't start on this machine. The sandbox stayed on `read-only` and its GitHub connector was off. It couldn't browse the repository or run tests. It was told what had already been decided.

| # | Finding | Verdict | What happened |
|---|---|---|---|
| 1 | In a paired sheet, files that auto-pairing leaves unmatched are dropped before the new check for missing links sees them. | True, older than the branch | **Left.** The pairing step shows the unmatched files and the user goes on from there. The sheet has never had them. |
| 2 | If Galaxy refuses to say what became of an import, for instance after a logout, the data landing page offers to import again. That could duplicate the data. | Confirmed | **Fixed:** the page doesn't offer it then. The message already says to look in the history. |
| 3 | While the rule wizard imports, its workbook shortcut still works and replaces the data under the rules. | Confirmed by reading | **Fixed:** the shortcut is hidden while importing. |
| 4 | Import reads the old link if the button is activated without taking the focus from the open cell. | Only for scripts | **Left.** A click or a key press by a user takes the focus away, and the grid also closes the cell if nothing else gets the focus (read in ag-grid 31.3.4). |
| 5 | A form that is closed during a job request can still send one check of the history. | True | **Left.** It's one read request without an effect. |
| 6 | If the sheet has no collection name, the form doesn't show that it can't check the import at the moment. | Confirmed by reading | **Fixed:** it shows the warning there too. |
| 7 | `fetchDatasets` and `fetchDatasetsToResponse` both send the same request and handle errors separately. | True, older than the branch | **Left.** The first reports upload progress through callbacks, and only the text for an error without a message differs. |

**Tests:** a new unit test for 2, and the one for going back in the rule wizard now covers 3. Nothing tests 6.
