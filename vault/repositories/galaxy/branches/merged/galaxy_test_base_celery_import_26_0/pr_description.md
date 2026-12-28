Follow-up to 🔀 #23525 - `galaxy_test.base.api` imports from the published `galaxy-test-base` package without `galaxy-app` installed.

`galaxy-test-base` doesn't depend on `galaxy-app`, but since #23525 `galaxy_test/base/api.py` imports `galaxy.celery` at module level. That import first shipped in 25.1.3, 26.0.2 and 26.1.2. In a clean environment with only the published package:

```console
$ uv pip install galaxy-test-base==26.0.2
$ python -c "import galaxy_test.base.api"
  File ".../site-packages/galaxy_test/base/api.py", line 17, in <module>
    from galaxy.celery import CELERY_APP_DEFAULTS
ModuleNotFoundError: No module named 'galaxy.celery'
```

With the package built from this branch installed over it, dependencies untouched and `galaxy-app` still absent:

```console
$ python -c "import galaxy_test.base.api; print('ok')"
ok
```

The import moves into the `celery_parameters` fixture, its only user. Tests that start a celery worker already need the app; everything else in the module no longer does.

***This makes `galaxy_test.base.api` importable from a clean install. `galaxy_test.base.populators`, and the selenium framework that imports it, still aren't, for unrelated packaging reasons that this PR doesn't touch.***

<details><summary>What still stops <code>populators</code></summary>

Each is independent of the celery import:

- `gxformat2>=0.23.0` has no upper bound, and `populators` imports `convert_and_import_workflow`, which newer gxformat2 releases no longer provide.
- `rocrate` is imported at module level but isn't a declared dependency.
- `galaxy.schema` is imported at module level but `galaxy-schema` isn't a declared dependency.

There may be more behind these. They need their own change: the `gxformat2` bound is shared with other packages, and the `setup.cfg` edits wouldn't merge forward cleanly.

</details>

## Risks

Risks are minimal - this change doesn't lock Galaxy into particular difficult to change choices (a two-way door). It moves one import in test support code; the fixture returns the same `CELERY_APP_DEFAULTS` as before.

## Context

Split from 🔀 #24137, whose new package test suite needs `galaxy_test.base.api` to import without the app; that PR carries the same commit until this one merges forward to `dev`. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>Keep as implemented; the <code>populators</code> packaging problems belong in a separate change.</summary>

Six scopes were weighed, including fixing the three `populators` dependency declarations here, adding only the `gxformat2` bound, retargeting to `release_25.1` and adding a test. Folding the packaging fixes in was rejected: the list of missing dependencies isn't known to be complete, a partial fix changes nothing observable, the unbounded `gxformat2` requirement is also in four other packaging files on `release_26.0`, and `setup.cfg` edits conflict merging forward.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/galaxy_test_base_celery_import_26_0/scope_evaluation/). Run via Fable 5.2 at default effort.

</details>

### ✅ Second Frontier Model Review

<details><summary>No findings on the one-commit diff.</summary>

A light read: the reviewer's sandbox failed to start, so it read the pushed commit and surrounding code through GitHub and couldn't search the whole checkout. No tests, builds or installs were run by it.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/galaxy_test_base_celery_import_26_0/codex_review/). Run via gpt-6.3-astra at none effort.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>None needed.</summary>

The branch is one commit that moves one import; it contains no refactoring to split out.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/galaxy_test_base_celery_import_26_0/baseline_refactor/). Run via Fable 5.2 at default effort, by the hardening coordinator rather than a subagent.

</details>

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All six items pass.</summary>

- [x] What does the user see when it fails? Nothing in Galaxy itself; without `galaxy-app`, a test using the `celery_parameters` fixture gets `ModuleNotFoundError: No module named 'galaxy.celery'`.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? N/A, no tests added.
- [x] Are baseline tests in their own leading commits (if applicable)? N/A
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/galaxy_test_base_celery_import_26_0/pr_checklist/). Run via Opus 5.6 at medium effort.

</details>

## How to test the changes?

- [x] Instructions for manual testing are as follows:
  1. In a fresh virtual environment with no Galaxy checkout on its path, `uv pip install galaxy-test-base==26.0.2` and run `python -c "import galaxy_test.base.api"`; it raises `ModuleNotFoundError: No module named 'galaxy.celery'`.
  2. Build the wheel from this branch (`uv build --wheel packages/test_base`) and install it with `uv pip install --no-deps --reinstall <wheel>`.
  3. Run the import again; it succeeds.

## License
- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
