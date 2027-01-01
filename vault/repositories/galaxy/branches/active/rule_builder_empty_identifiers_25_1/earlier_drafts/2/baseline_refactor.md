# Refactoring first

The history was put in this order by the [first run](../1/baseline_refactor.md), and it was kept after the scope grew. This wasn't run a second time: the expansion is one commit at the end and needed no new preparation.

| Commit | Kind |
| --- | --- |
| Baseline tests for the rule builder's Create button | Tests, pass on the base |
| List the rule builder's link columns in one place | Refactoring |
| Keep the errors of rules out of the rules | Fix: a failed rule disables the button at once, and errors aren't saved |
| Report mapped columns that don't exist at once | Small change: before the click instead of after it |
| Refuse rows without an identifier in the rule builder | The issue |
| Refuse rows without a collection name or link in the rule builder | The expansion |
