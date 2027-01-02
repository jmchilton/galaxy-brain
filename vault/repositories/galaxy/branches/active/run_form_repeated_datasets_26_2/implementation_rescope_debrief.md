# Rescope debrief

The [first scope evaluation](earlier_drafts/1/scope_evaluation.md) asked for two additions. The version before them is kept as [`original_scope`](alts/original_scope.md).

| Addition | How |
| --- | --- |
| Inputs left empty say why | `FormElement.vue` shows a note as long as nothing is chosen |
| If only one of the inputs takes the dataset as it is, that one keeps it | The options now carry `implicit_conversion: true` if they only match through a conversion. A FASTA file fills the genome input, although a table input could convert it |

## Checks after the change

- **Reviews:** a [normal review](subagents/rescope_review.md) with a [look at the tests](test_challenges_debrief.md), [browser tests](polish_e2e_tests_debrief.md), [Codex](codex_review.md), [quality](thermo_nuclear_review.md), [history](baseline_refactor.md) and [performance](performance_challenges_debrief.md).
- **What they changed:** the text of the note, which gave a wrong reason in some cases. One function now names and marks matched datasets. Before, a selected dataset after the first 50 options missed the mark. One more case in an API test.
- **Second scope evaluation:** [keep the branch as it is](scope_evaluation.md).
