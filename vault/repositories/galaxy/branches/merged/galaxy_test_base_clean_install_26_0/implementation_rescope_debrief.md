# Re-scope: declare every direct import

The first scope evaluation ([earlier_drafts/1/scope_evaluation.md](earlier_drafts/1/scope_evaluation.md)) found four packages `galaxy_test.base` imports directly without declaring. John, 2026-12-28: "galaxy_test.base imports them directly - absolutely this is a bug - please fix it."

The branch is still one commit, amended from `66994016600` to `72d6fe79828`. The original is kept as [alts/original_scope.md](alts/original_scope.md).

## What changed

- `packages/test_base/setup.cfg` also declares `galaxy-tool-util-models>=26.0`, `pydantic>=2.7.4`, `referencing` and `typing-extensions`.
- `packages/test_selenium/setup.cfg` also declares `galaxy-schema` and `seletools`. John named only `galaxy_test.base`; I applied the same rule to the other package the branch touches. `galaxy_test/selenium/test_workflow_landing.py:3` and `test_history_multi_view.py:1` import them directly.

## Choices

- `galaxy-tool-util-models` carries `>=26.0` because upstream `ad3ea80e749` gave its other dependents that bound, after a stale copy broke upgraded environments. Codex raised this.
- `pydantic>=2.7.4` matches the nine sibling packages that declare it.
- `galaxy-schema` stays unbounded, like nearly every `galaxy-*` requirement under `packages/`. Codex flags that a 25.0 `galaxy-schema` would satisfy it and fail to import. Left for John.
- The new lines sit away from the `gxformat2` line and the end of the list, so merging into `release_26.1` conflicts only on `gxformat2`, one hunk per file. The review subagent found the first placement gave two hunks per file.

## Evidence

Clean installs of `72d6fe79828` with #25541 applied, `galaxy-*` dependencies from the branch's source:

| Install | Python | gxformat2 | Result |
|---|---|---|---|
| `galaxy-test-base` | 3.12 | 0.24.0 | all 15 `galaxy_test.base` modules import |
| `galaxy-test-selenium` | 3.12 | 0.24.0 | those 15, plus `framework`, `test_workflow_landing` and `test_history_multi_view` |
| `galaxy-test-base`, `gxformat2==0.23.0` | 3.10 | 0.23.0 | all 15 import |

The new lines change no install result; the installed metadata lists them.

## Not done here

- `galaxy-selenium` imports `seletools` (`lib/galaxy/selenium/has_driver.py:32`) and declares it only through `galaxy-navigation`. Same bug, third package.
- `jsonschema` has no floor, though `json_schema_utils.py` passes `registry=`, which needs 4.18.
- `galaxy-test-api` fails a clean install: `conftest.py:13` imports `galaxy.celery`, and six test modules import server packages. Needs code changes.
