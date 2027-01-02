# Original scope: nothing says why an input is empty

`run_form_repeated_datasets_26_2_alt_original_scope` at `0578e55a644`. It empties every required input that would start on the same dataset or collection. Two things differ from the main branch, as the [first scope evaluation](../earlier_drafts/1/scope_evaluation.md) asked:

- **No note:** the inputs are empty and marked as required, without a reason.
- **Converted datasets count like direct matches:** if a FASTA file is the newest dataset, a genome input is emptied too, because a table input could convert the file.
