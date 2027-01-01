Three refactorings of the base branch now come before the fixes: the query for an invocation and its subworkflow invocations is shared, the jobs that use a dataset are typed by the kind of dataset, and putting a rerun in the place of a failed job has its own module.

Run via Claude Opus 5.6. Nothing was pushed. The old head was `21b69cfb065`, the new head is `0d345ac7042`, and their trees are identical.

## Commits

| Commit | Kind | Subject |
| --- | --- | --- |
| `345aa6dc8cc` | test | Baseline tests: a rerun by another user doesn't change a workflow run (unchanged) |
| `8b6184c3b8c` | refactoring | Share the query for an invocation and its subworkflow invocations (unchanged) |
| `bdec757ccbe` | refactoring | Type the jobs that use a dataset as input by the kind of dataset |
| `4a627103807` | refactoring | Move putting a rerun in the place of a failed job to its own module |
| `94f2490fd8d` | fix | Replace the failed elements of all output collections of a rerun job |
| `046ebac338a` | fix | Remap reruns that have other outputs than the failed job |
| `99375d848db` | fix | Don't submit a rerun that can't take the place of the failed job |
| `0d345ac7042` | fix | Link a workflow run to the rerun of a failed job |

## Refactorings

- **Shared query**: `_select_recursive_invocation_ids` is split out of the query for the last update of an invocation. The link fix uses it too.
- **Types**: `dependent_jobs` is declared on history and library datasets separately. Only annotations change.
- **Own module**: `_remap_job_on_rerun` and its two helpers leave `DefaultToolAction` for functions in `lib/galaxy/tools/actions/rerun.py`.

The move used to come after three of the fixes. It now starts from the base code, so the base's bugs were put back into it, and each fix removes its own:

- the loop that skips every second output collection
- the error when the outputs of the two jobs differ
- the commits along the way, and errors that are only logged

One detail of the move is not a literal copy. A job of a mapped over step is replaced through its own link to the implicit jobs. The base went through the jobs of each output collection. The result should only differ for a mapped over job without output collections, whose link the base left alone. No test covers that case.

## Order of the fixes

The three fixes of existing behavior come first and the workflow link last, so the link is built on a remap that handles all outputs and is done in one transaction. Each fix carries its tests.

`test_workflow_follows_reruns_with_other_outputs` starts in the second fix, where it checks the waiting job. The link commit adds its checks of the workflow run.

## Checks

| Commit | ruff, black | mypy | Unit tests | API tests |
| --- | --- | --- | --- | --- |
| `4a627103807` (refactorings only) | pass | pass | 29 passed, 18 skipped | 8 passed |
| `046ebac338a` | pass | pass | 29 passed, 18 skipped | 3 passed |
| `99375d848db` | pass | pass | 30 passed, 18 skipped | not run |
| `0d345ac7042` | pass | not run | 31 passed, 19 skipped | not run |

- Unit tests are `test_actions.py` and `test_galaxy_mapping.py`. mypy covered tools, model, jobs, managers and `test_actions.py`.
- The API tests on the refactorings are the existing ones for resuming (`test_workflow_resume*`, `test_run_rename_when_resuming_jobs`, `test_no_hide_on_rerun`), `test_rerun_exception_handling` and the baseline test.
- The API tests on `046ebac338a` are those of the first two fixes and the baseline test. `94f2490fd8d` was not checked on its own.
- The new tests were not run against the commit before their fix in this pass.
