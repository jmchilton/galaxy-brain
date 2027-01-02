# Rescope debrief

The preview of pairs now shows the name that each pair will get, as the [first scope evaluation](earlier_drafts/1/scope_evaluation.md) asked. The version before is kept as [`original_scope`](alts/original_scope.md).

| Commit | What changed |
| --- | --- |
| Show the names of pairs before the upload starts | New. The preview and the upload use the same function, `getPairNames` |
| Let users choose the same local file again | New. 26.2 has the same lines. Without them, the browser test adds files twice under Selenium |
| Keep the name of a pair if it comes up once | Now has a test |
| Keep all files of a list | The preview no longer tells users to change the names, as those of library datasets are fixed |

## Checks after the change

- **Reviews:** a [normal review](subagents/rescope_review.md) with a [look at the tests](test_challenges_debrief.md), [Codex](codex_review.md), and a [quality review](thermo_nuclear_review.md) with a [look at the history](baseline_refactor.md). Codex found the problem with the file input and the wrong advice in the preview.
- **Second scope evaluation:** [keep the branch as it is](scope_evaluation.md).
