# Re-scope debrief

Expanded, as the [scope evaluation](earlier_drafts/1/scope_evaluation.md) recommended. The issue says other tables with `clickable-rows` "need a look". The original is kept as an [alt branch](alts/original_scope.md).

- **`GTable`:** a column can set `rowButton`, for every row or per row. `GTable` then puts the cell's content in a button. Its click reaches the row as a mouse click does, and it says whether the row's details are shown. Nothing changes for a table that doesn't set it.
- **Tables that use it:** data libraries and their folders, remote sources and folders, workflow search results (`TrsSearch`), a workflow step's jobs (`JobStepJobs`), and the admin job, container and dependency tables. Files to import already have a checkbox, so they get no button.
- **Selection dialogs:** they use it in place of the button this branch first added there. That one, and the folder button that was there before, showed no focus ring. Both have one now.
- **`JobStepJobs`:** "View Job in New Tab" moved from the job ID to its own column next to it, because a button can't hold a link.
- **Tests:** three unit tests for `GTable`, red first, and a browser test that opens a data library and its folder with keys only. The other tables have no keyboard test of their own.

The expansion is one commit, on top of the original scope.
