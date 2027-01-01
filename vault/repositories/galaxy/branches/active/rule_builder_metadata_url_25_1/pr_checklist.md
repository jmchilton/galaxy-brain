Run via Claude Opus 5.6 at default effort.

- [x] What does the user see when it fails? A red message under the rule, or a page saying "A problem was encountered." with the reason; "Apply" with nothing chosen shows no message.

  <details>

  Read from the code, not run. This branch changes none of these messages.

  - **A menu entry the rule doesn't know:** "Unknown metadata type [...]" in red under the rule, and no new column. Every entry in the menu works now, but saved or pasted rules that use the old names (`url`, `url_deferred`) still show it. The "Upload" button can stay enabled; clicking it then says "You have undefined columns in your rules."
  - **"Apply" with nothing chosen:** no message. The form stops updating until the user resets, goes back or closes it. This is an older problem, for every source of rows.
  - **No "URL" definition:** "Upload" is disabled, and a warning says to specify a source column.
  - **Galaxy refuses the import, or the job fails:** the error page shows Galaxy's message. In the upload window, "Okay" goes back to the rules. The full-page form has no "Okay" there, only its own "Back".
  - **One file can't be fetched:** no message in the form, which finishes as usual. A dataset turns red in the history. For a collection, the whole collection fails and lists the files' errors.

  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, they click the real menus and check the new cells and the "Upload" button.
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, `daae8b9e9ba` has only tests.
- [x] Are the comments free of excess archeology? Yes, the diff adds no comments.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
