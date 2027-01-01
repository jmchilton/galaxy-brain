# Sample sheets lose samples with the same identifier, or none

Seen while building other branches, not in the Galaxy field guides' findings. The records:

- [Scope evaluation of `fetch_import_failures_26_2`](../../../branches/active/fetch_import_failures_26_2/scope_evaluation.md), "Expand: refuse rows with a missing or repeated identifier". Scripts were run there, but no whole import.
- [`rule_builder_empty_identifiers_25_1`](../../../branches/active/rule_builder_empty_identifiers_25_1/index.md), whose implementation debrief lists it as a separate problem.
- [Review of #25247](../../../reviews/archived/25247/initial_review.md), P2 1: a two-column paste fills the sheet with empty identifiers.

What they say:

- Links that end in the same file name, such as `s1/quant.sf` and `s2/quant.sf`, both get the identifier `quant` from Galaxy. Only the last sample is stored, and the form says "successfully created!".
- Pairs pasted in two columns without a header get no identifier. One pair called `None` is stored, with the values typed for the first pair and the files of the last.
- The cause of the repeated names: `withAutoListIdentifiers` adds `_2` to the whole file name and then strips the extension, which takes the `_2` along.
