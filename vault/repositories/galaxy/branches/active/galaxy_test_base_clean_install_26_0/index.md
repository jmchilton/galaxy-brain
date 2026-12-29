---
upstream_base_branch: release_26.0
related_records: galaxy/branches/galaxy_test_base_celery_import_26_0
pr: 25615
pr_title: "[26.0] Declare the packages galaxy-test-base and galaxy-test-selenium import"
---
# Declare the packages galaxy-test-base and galaxy-test-selenium import

- [PR #25615](https://github.com/galaxyproject/galaxy/pull/25615)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/galaxy_test_base_clean_install_26_0)

## Status

One commit, `9e38c06f418`, on `release_26.0`; John reviewed it and approved opening the PR on 2026-12-29.

[#25615](https://github.com/galaxyproject/galaxy/pull/25615) is open, not draft.

Fork CI on `9e38c06f418` passed, `Test Galaxy packages` included, except macOS startup, which never got a runner (unrelated).

## Polish

- [PR description](pr_description.md), [titles](pr_titles.md), [labels](pr_tags.md)
- [Checklist](pr_checklist.md), [clean-install evidence](clean_install_evidence.md), [polish debrief](polish_debrief.md)

## Scope

Both packages declare every package they import directly. #25541, now merged, moved the `galaxy.celery` import into the fixture that needs it.

- `gxformat2>=0.23.0,<0.25.0` in `packages/test_base` and `packages/test_selenium`. Both import `convert_and_import_workflow`, which 0.25.0 removed.
- `rocrate<0.15.0` (the limit `galaxy-data` uses) and `galaxy-schema` in `packages/test_base`. A clean install fails without these and the `gxformat2` limit.
- `galaxy-tool-util-models>=26.0`, `pydantic>=2.7.4`, `referencing` and `typing-extensions` in `packages/test_base`, and `galaxy-schema` and `seletools` in `packages/test_selenium`. These were installed only through other dependencies.

`galaxy-app` and `galaxy-web-apps` don't need the `gxformat2` limit: they don't use that function, and `ImporterGalaxyInterface`, missing from 0.25.0, is back in 0.26.0. Published `galaxy-app` 26.0.2 imports `galaxy.managers.workflows` with gxformat2 0.30.0.

The original scope is kept as [alts/original_scope.md](alts/original_scope.md).

## Evidence

[clean_install_evidence.md](clean_install_evidence.md): clean Python 3.12 installs of `9e38c06f418` and its base, which contains [#25541](https://github.com/galaxyproject/galaxy/pull/25541).

| | gxformat2 | `galaxy_test.base` | with `galaxy_test.selenium` |
|---|---|---|---|
| before | 0.30.0 | 13 of 14 modules import | 14 of 70 |
| after | 0.24.0 | 14 of 14 | 70 of 70 |

`galaxy-test-base` alone also imports on Python 3.10 with `gxformat2==0.23.0`. Before the change, limiting `gxformat2` by hand leaves `populators` failing on `rocrate`, then on `galaxy.schema`.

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
