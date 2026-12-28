---
upstream_base_branch: release_26.0
related_records: galaxy/branches/galaxy_test_base_celery_import_26_0
---
# Declare the packages galaxy-test-base and galaxy-test-selenium import

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.0...jmchilton:galaxy:galaxy_test_base_clean_install_26_0?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/galaxy_test_base_clean_install_26_0)

## Status

Hardening stopped 2026-12-28 on a scope recommendation to expand slightly, for John to decide: one unchanged commit on `release_26.0` `b375db4677e`, head `66994016600`.

No PR.

Fork CI passed on `66994016600`.

## Scope

- `gxformat2>=0.23.0,<0.25.0` in `packages/test_base` and `packages/test_selenium`. Both import `convert_and_import_workflow`, which 0.25.0 removed.
- `rocrate<0.15.0` (the limit `galaxy-data` uses) and `galaxy-schema` in `packages/test_base`.

`galaxy-app` and `galaxy-web-apps` don't need the limit: they don't use that function, and `ImporterGalaxyInterface`, missing from 0.25.0, is back in 0.26.0. Published `galaxy-app` 26.0.2 imports `galaxy.managers.workflows` with gxformat2 0.30.0.

## Evidence

Clean Python 3.12 installs from source, 2026-12-28, both with [#25541](https://github.com/galaxyproject/galaxy/pull/25541) applied:

| | gxformat2 | `galaxy_test.base.*` | `galaxy_test.selenium.framework` |
|---|---|---|---|
| before | 0.30.0 | `populators` fails | fails |
| after | 0.24.0 | all import | imports |

Without #25541, `api` and `populators` still fail on `galaxy.celery`, so a working clean install needs both.

Rechecked while hardening, same day, with the `galaxy-*` dependencies also installed from the branch's source: the table holds, and all 15 `galaxy_test.base` modules import. `galaxy-test-base` alone also imports on Python 3.10 with `gxformat2==0.23.0`. Each added line is needed: before the change, limiting `gxformat2` by hand leaves `populators` failing on `rocrate`, then on `galaxy.schema`.

## Merge forward

Both files conflict on `release_26.1`, which needs `gxformat2>=0.28.0` and no longer uses the removed function. Keep 26.1's `gxformat2` line and take the `rocrate` and `galaxy-schema` lines; every branch through `dev` lacks them. `release_26.2` and `dev` have no `setup.cfg` for these packages, so there the two lines go into `packages/test_base/pyproject.toml` by hand.

## Decisions

- 2026-12-28, John: make this its own branch.
- `rocrate` is declared rather than imported lazily.

## Open scope question

[scope_evaluation.md](scope_evaluation.md) recommends also declaring `galaxy-tool-util-models`, `pydantic>=2.7.4`, `typing-extensions` and `referencing` in `packages/test_base`. `galaxy_test.base` imports them directly, and they install through other dependencies today, so no install result changes. It also found `galaxy-test-api` fails a clean install the same way, as work for another branch.

Hardening so far: [codex_review.md](codex_review.md) (nothing changed), [baseline_refactor.md](baseline_refactor.md) (nothing to split).
