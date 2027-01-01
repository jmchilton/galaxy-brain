Run via Claude Opus 5.6 at high effort.

- [x] What does the user see when it fails? The form names the samples that are wrong and says how to fix them, and the create button stays disabled. Apply Rules gives no such message for samples that don't fit together.
  <details>

  **Links and history datasets.** The messages are in a yellow box at the top of the form, before anything is created:

  - **Only a reverse file:** "There is a reverse file but no forward file for a. Filter out the row, or correct your data: add the forward file, or use the indicator "unpaired" if the file has no partner."
  - **An unpaired file beside a paired one:** "There is an unpaired file next to a forward or reverse file for a. …"
  - **The same indicator twice:** "There is more than one file with the same pair indicator for a. …"
  - **An unknown indicator:** "There is an unknown pair indicator: a / "x". Use one of F, R, 1, 2, …"
  - **The same identifier twice in a list:** "There is more than one file with the identifier a. …"

  If many samples have the same problem, the message names five and counts the rest. In the wizards, the wizard's own create button is disabled.

  **Apply Rules.** The button is disabled if a rule fails, a chosen column doesn't exist or no identifier is chosen, each with a message. The pairs aren't checked, because Galaxy makes them later. If a sample has only a reverse file, or an unpaired file beside a paired one, Galaxy still leaves a file out without a message. That is the same as before this branch. Only the help text now says that a reverse file needs a forward file.

  **Plain pairs.** With the normal pair indicator, a sample with only one file is still accepted without a message, as before.

  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, they fill in the real form and check the collection it asks for, the messages and the button.
  <details>

  None of them calls the new helper functions directly, so the code can be reorganized without changing the tests. They would notice, for example, a lone forward file that isn't made unpaired, a partner taken from the wrong list, or a wrong sample that isn't reported.

  One API test and two browser tests check the collection that Galaxy really stores.

  Small gaps:

  - No test for the message about a column that doesn't exist.
  - No test that the box with the messages can't be closed.
  - A simple list of pairs from history datasets, with a lone file, is only tested in the browser.

  This is from reading the tests. They weren't run for this checklist.

  </details>
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, the first commit only adds tests.
  <details>

  Later commits change what three of its cases expect. Repeated and unknown indicators are now reported in the form, not on an error page after the click.

  </details>
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
