---
upstream_base_branch: release_26.0
related_records: galaxy/branches/galaxy_test_base_celery_import_26_0
---
# Declare the packages galaxy-test-base and galaxy-test-selenium import

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.0...jmchilton:galaxy:galaxy_test_base_clean_install_26_0?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/galaxy_test_base_clean_install_26_0)

## Status

Re-scoped and hardened 2026-12-28, READY for review: one commit on `release_26.0` `b375db4677e`, head `72d6fe79828`.

No PR.

Fork CI passed on the original scope, `66994016600`, and was still running on `72d6fe79828` at hand-off.

## Scope

Both packages declare every package they import directly, except `galaxy.celery`, which #25541 handles.

- `gxformat2>=0.23.0,<0.25.0` in `packages/test_base` and `packages/test_selenium`. Both import `convert_and_import_workflow`, which 0.25.0 removed.
- `rocrate<0.15.0` (the limit `galaxy-data` uses) and `galaxy-schema` in `packages/test_base`. A clean install fails without these and the `gxformat2` limit.
- `galaxy-tool-util-models>=26.0`, `pydantic>=2.7.4`, `referencing` and `typing-extensions` in `packages/test_base`, and `galaxy-schema` and `seletools` in `packages/test_selenium`. These were installed only through other dependencies.

`galaxy-app` and `galaxy-web-apps` don't need the `gxformat2` limit: they don't use that function, and `ImporterGalaxyInterface`, missing from 0.25.0, is back in 0.26.0. Published `galaxy-app` 26.0.2 imports `galaxy.managers.workflows` with gxformat2 0.30.0.

The original scope is kept as [alts/original_scope.md](alts/original_scope.md).

## Evidence

Clean Python 3.12 installs from source, 2026-12-28, both with [#25541](https://github.com/galaxyproject/galaxy/pull/25541) applied:

| | gxformat2 | `galaxy_test.base.*` | `galaxy_test.selenium.framework` |
|---|---|---|---|
| before | 0.30.0 | `populators` fails | fails |
| after | 0.24.0 | all import | imports |

Without #25541, `api` and `populators` still fail on `galaxy.celery`, so a working clean install needs both.

Rechecked on `72d6fe79828` while hardening, with the `galaxy-*` dependencies also installed from the branch's source: the table holds, and all 15 `galaxy_test.base` modules import. `galaxy-test-base` alone also imports on Python 3.10 with `gxformat2==0.23.0`. Before the change, limiting `gxformat2` by hand leaves `populators` failing on `rocrate`, then on `galaxy.schema`.

## Merge forward

- **`release_26.1`**: each file conflicts once, on the `gxformat2` line. Keep 26.1's `gxformat2>=0.28.0`; it no longer uses the removed function. Every other line merges cleanly and is still needed.
- **`release_26.2` and `dev`**: these have no `setup.cfg` for the two packages, so the merge drops the change and the lines go into `pyproject.toml` by hand. `packages/test_base/pyproject.toml` needs all six non-`gxformat2` lines. `packages/test_selenium/pyproject.toml` needs only `galaxy-schema`, because the `seletools` import is gone there. Those branches write `galaxy-tool-util-models` without a bound.

## Decisions

- 2026-12-28, John: make this its own branch.
- `rocrate` is declared rather than imported lazily.
- 2026-12-28, John: a package importing something it doesn't declare is a bug; fix it here.

## Follow-ups

From [scope_evaluation.md](scope_evaluation.md), each for its own branch:

- `galaxy-test-api` fails a clean install, on every branch from 26.0 to `dev`.
- `galaxy-test-selenium` on `release_26.1` and later imports `galaxy.tools` from `galaxy-app` without declaring it.
- Other packages import without declaring, e.g. `galaxy-selenium` and `seletools`.
- `galaxy-schema` and most other `galaxy-*` requirements have no lower bound.
