# Component - Workflow Extraction

Update `vault/research/Component - Workflow Extraction.md` to the current code. Cover the Vue form (`WorkflowExtractionForm.vue` and its cards): how the summary becomes rows, which rows are ticked (from a history and from a notebook), how input names, step labels and output labels are made and checked, and what is sent. Cover the summary and extraction endpoints, the server's rules for names and labels, and where the Vitest, API and browser tests are. Drop the Mako template and web controller. Leave model relationships to `Component - Workflow Extraction Models`.

## Why

The note still describes the Mako page, which Galaxy no longer has. `PR 21935` and `PR 22706` record single changes, not how the form names and selects inputs today.

## Requested by

- `vault/repositories/galaxy/branches/active/extraction_unticked_input_names_26_2`: how the form names inputs, and which names must be unique.
