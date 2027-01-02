# A chosen dataset is replaced by the newest one while the run form is open

Row G2 of the findings triage. Not in the field guides' findings list. It was found while working on [`run_form_repeated_datasets_26_2`](../../../branches/active/run_form_repeated_datasets_26_2/index.md), by reading the code and in a component test, never in a browser:

- [Scope evaluation](../../../branches/active/run_form_repeated_datasets_26_2/scope_evaluation.md), scopes 2 and 4, and the [earlier one](../../../branches/active/run_form_repeated_datasets_26_2/earlier_drafts/1/scope_evaluation.md), scope 4
- [Performance check](../../../branches/active/run_form_repeated_datasets_26_2/earlier_drafts/1/performance_challenges_debrief.md), "Seen on the way"

The claims:

1. The user picks a dataset that isn't among the first 50 options of an input, by scrolling or searching.
2. The history changes, for example because a job finishes. The form loads its first 50 options again and doesn't find the dataset.
3. The input takes the newest dataset instead, without a message and with the tick still on.
4. The same happens with a landing request or a rerun that names an older dataset, and with a chosen dataset that gets a new ID when it is converted.

What was checked is in the [debrief](debrief.md).
