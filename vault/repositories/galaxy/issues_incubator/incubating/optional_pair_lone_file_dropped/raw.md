# With the optional pair indicator, a sample with only a forward file is stored empty

Seen by an agent while working on the branch `rule_builder_empty_identifiers_25_1`, which doesn't fix it. It isn't in the field guides' findings list. Evidence:

- [First rescope review](../../../branches/active/rule_builder_empty_identifiers_25_1/subagents/rescope_review_1.md), problem 1 and its "Separate issue". It ran the form and the code that stores an import, for a lone forward file.
- [Scope evaluation](../../../branches/active/rule_builder_empty_identifiers_25_1/earlier_drafts/2/scope_evaluation.md), "Expand: a lone forward file becomes unpaired". It advised an issue of its own.

The claim: in the rule builder, with "Optional Paired-end Indicator", such a sample becomes an empty element of a `list:paired_or_unpaired`, with no message. `updateUnpairedIdentifiers` should make it `unpaired`, but looks for `elements["forward"]` in a list, so it never finds one.

Both also say that the parser for Galaxy's own workbook for paired or unpaired lists always makes a `list:paired`.
