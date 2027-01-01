# Original scope

Branch: `fetch_import_failures_26_2_alt_original_scope` (`907881ed793`, on `release_26.2`).

The import forms report what failed to import and keep what was typed into them, as in the main branch. The links in the sample sheet can't be edited, though. To correct one, people have to go back a step, and that discards what they typed into the sheet. The main branch adds one commit that makes the links editable, takes a value whose cell is still open, and puts edited links into the downloadable spreadsheet.

State of the checks at this commit: 818 unit tests passed just before a cleanup of one test file. The last type check and browser tests were run on the same code before its history was rearranged, not again after.

This branch is kept as it was and lacks the corrections made since. The same scope with them is the main branch up to `3d59c703a46`.
