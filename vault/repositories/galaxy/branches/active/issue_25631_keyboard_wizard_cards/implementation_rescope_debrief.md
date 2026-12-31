# Re-scope debrief

Expanded, as the [scope evaluation](earlier_drafts/1/scope_evaluation.md) recommended. The issue says other tables with `clickable-rows` "need a look". The original is kept as an [alt branch](alts/original_scope.md).

- **`GTable`:** a column can set `rowButton`, for every row or per row. `GTable` then lays a button over the cell, named after its content. The mouse passes through it, so the text can still be selected. Its click reaches the row as a mouse click does, and it says whether the row's details are shown. Nothing changes for a table that doesn't set it.
- **Tables that use it:** data libraries and their folders, remote sources and folders, workflow search results (`TrsSearch`), a workflow step's jobs (`JobStepJobs`), and the admin job, container and dependency tables. Files to import already have a checkbox, so they get no button.
- **Selection dialogs:** they use it in place of the button this branch first added there. That one, and the folder button that was there before, showed no focus ring. Both have one now.
- **`JobStepJobs`:** "View Job in New Tab" moved from the job ID to its own column next to it, so the row's button is named after the job ID alone.
- **Tests:** unit tests for `GTable` and `ResolutionIndex`, red first, and browser tests that open a data library and its folder, and a remote file source and its folder, with keys only. A small `tab_to_row` helper finds a row's button by its label. The other tables have no browser test of their own.

The expansion was folded into the history: one commit for `GTable`, one for the dialogs, one for the other tables.
