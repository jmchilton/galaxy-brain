# Refactoring first

The history was put in this order by the [first run](earlier_drafts/1/baseline_refactor.md). It was kept by hand when the scope grew, and not run again as a process.

| | Commit | Kind |
| --- | --- | --- |
| `c25856bec0b` | Baseline tests for the rule builder's Create button | Tests, pass on the base |
| `ed9c468148c` | List the rule builder's link columns in one place | Refactoring |
| `4cc63198180` | Keep the errors of rules out of the rules | Fix: a failed rule disables the button at once, and errors aren't saved |
| `d704baa30c0` | Fill up short pasted rows in the rule builder | Fix that the next commits need |
| `87d472a0f66` | Report rules that can't be applied like other failed rules | The second expansion |
| `161cd2b3426` | Report mapped columns that don't exist at once | Small change: before the click instead of after it |
| `5ca7f2ab24f` | Refuse rows without an identifier in the rule builder | The issue |
| `9b8757e0440` | Refuse rows without a collection name or link in the rule builder | The first expansion |

Each commit passes with its own unit tests.
