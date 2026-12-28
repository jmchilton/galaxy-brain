Run via Fable 5.2 at default effort.

**Recommendation: keep as implemented.** Don't expand or contract the code change. The packaging problems that still stop `galaxy_test.base.populators` importing belong in a separate follow-up branch, not this PR. One thing should change before the PR opens, and it is wording only: the commit message says the celery import made "`galaxy_test.base.api` - and populators and the selenium framework above it - unimportable", which reads as if this commit makes all three importable. On `release_26.0` it only does that for `api`. Say so in the PR description, and reword the commit message if John is willing to amend it.

I did weigh the standing guidance to prefer a modest expansion. The expansion on offer here isn't modest: the `gxformat2` problem is not specific to `galaxy-test-base`, and nobody has yet found the end of the list of missing dependencies.

## What I checked

All read from the worktree; nothing was installed or run.

| Claim | Result |
| --- | --- |
| Module-level `from galaxy.celery import CELERY_APP_DEFAULTS` in `lib/galaxy_test/base/api.py` | Present on `origin/release_25.1`, `origin/release_26.1` and `origin/dev`; gone on this branch. |
| `populators.py` imports `convert_and_import_workflow` from `gxformat2` | True on `release_25.1` and this branch. `release_26.1` and `dev` import `python_to_workflow` instead (commit `96599da3def`). |
| `gxformat2` requirement in `packages/test_base` | `gxformat2` on 25.1, `gxformat2>=0.23.0` on 26.0, `>=0.28.0` on 26.1, `>=0.30.0` on dev. No upper bound anywhere. |
| `rocrate` and `galaxy.schema` imported by `populators.py` at module level, not declared | True on every branch from 25.1 through dev. |
| `galaxy-schema` as a dependency of `galaxy-test-base` | Acceptable in the layering. `packages/packages_by_dep_dag.txt` puts `schema` a tier before `test_base`, and `galaxy-schema` only needs `galaxy-tool-util-models`, `galaxy-util` and `pydantic[email]`. |
| `packages/test_base/setup.cfg` on dev | Doesn't exist; dev declares dependencies in `packages/test_base/pyproject.toml`. |

I did not verify which `gxformat2` release removed `convert_and_import_workflow`; that comes from `import_check_evidence.md`.

Two things the evidence note doesn't say:

- The unbounded `gxformat2>=0.23.0` is also in `packages/app/setup.cfg`, `packages/web_apps/setup.cfg`, `packages/test_selenium/setup.cfg` and the root `pyproject.toml` on `release_26.0`. `lib/galaxy/managers/workflows.py` imports `gxformat2.interface.ImporterGalaxyInterface`, and `lib/galaxy_test/selenium/framework.py` imports both that and `convert_and_import_workflow`. Commit `96599da3def` dropped both names from Galaxy when gxformat2 dropped them, so the published 26.0 `galaxy-app` likely has the same problem as `populators`. Galaxy itself is safe only because `pinned-requirements.txt` pins `gxformat2==0.23.0`.
- `packages/test_base/build/` and `packages/test_base/galaxy_test_base.egg-info/` are still in the worktree (ignored by git), left from the hand check. The coordinator removed them after this report was written.

## Scopes considered

### 1. As implemented (recommended)

Move the `galaxy.celery` import into the `celery_parameters` fixture, one commit against `release_26.0`. `galaxy_test.base.api` and twelve of the thirteen other `galaxy_test.base` modules import from a clean install.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes a real, self-contained defect, with hand-check evidence.</li><li>Touches only `api.py`, so it merges forward to 26.1 and dev without conflict, which #24137 is waiting on.</li><li>Matches John's decisions to split it out and keep it atomic.</li></ul> | <ul><li>`populators` and the selenium framework stay unimportable from the published 26.0 packages.</li><li>The commit message overstates the effect unless reworded.</li></ul> |

### 2. Also fix all three `populators` dependency declarations in this PR

Add a second commit to `packages/test_base/setup.cfg`: bound `gxformat2` below 0.25, declare `rocrate` and `galaxy-schema`.

| Pros | Cons |
| --- | --- |
| <ul><li>Would make the commit message's claim about `populators` true, if the list is complete.</li><li>Reviewers tend to like related packaging bugs fixed together.</li></ul> | <ul><li>The list isn't known to be complete. The hand check stopped at the third failure, so this could ship and still leave `populators` unimportable.</li><li>Bounding `gxformat2` in `galaxy-test-base` alone is the wrong fix; the same bound is needed in four other places on 26.0.</li><li>`setup.cfg` edits conflict on the merge forward: 26.1 has a different `gxformat2` floor, and dev deleted the file.</li><li>Finding the full list means repeated install-and-import runs, which is a task of its own.</li></ul> |

<details>
<summary>Why this isn't the usual "too narrow" case</summary>

The guidance favors expansion when related bugs sit in touched code or the fix generalizes. Here the related bugs are in a different file, each has a different set of affected branches, and one of them spans five packaging files. A partial fix has no user-visible value, because `populators` either imports or it doesn't.
</details>

### 3. Add only the `gxformat2` upper bound in this PR

The one cause specific to `release_25.1` and `release_26.0`.

| Pros | Cons |
| --- | --- |
| <ul><li>Small, and only the old branches need it.</li></ul> | <ul><li>`populators` still fails on `rocrate`, so nothing observable changes.</li><li>Leaves `galaxy-app`, `galaxy-web-apps` and `galaxy-test-selenium` with the same unbounded requirement.</li><li>Guaranteed conflict merging forward to 26.1.</li></ul> |

### 4. Packaging fixes as a separate follow-up branch (recommended follow-up)

A branch titled something like "Make galaxy-test-base importable from a clean install", with two parts that may want different targets. The `gxformat2` bound goes on the oldest supported branch that uses the removed names, across every package that declares it. The `rocrate` and `galaxy-schema` declarations apply to every branch through dev. It should finish the hunt for missing dependencies and end with `populators` importing in a clean environment.

| Pros | Cons |
| --- | --- |
| <ul><li>Can be scoped by what it has to achieve, with the check that proves it.</li><li>Lets each part take the right target and merge-forward path.</li><li>Doesn't hold up this commit or #24137.</li></ul> | <ul><li>Two PRs where a reviewer might have accepted one.</li><li>Until it lands, the selenium framework still can't be used from published 26.0 packages.</li></ul> |

Declaring `rocrate` pulls a fairly heavy dependency into `galaxy-test-base`. `galaxy-data` already carries it as `rocrate<0.15.0`. Making the `rocrate` import in `populators.py` lazy is the alternative, and is John's call in that branch.

### 5. Retarget to `release_25.1`

#23525 introduced the import there, and the same four-line move applies.

| Pros | Cons |
| --- | --- |
| <ul><li>Oldest branch with the bug, per Galaxy's policy.</li><li>25.1 merges forward into 26.0 routinely (#25533 did so today).</li></ul> | <ul><li>John chose `release_26.0` on 2026-12-26.</li><li>`populators` on 25.1 has the same three packaging problems, so the gain there is equally partial.</li></ul> |

Not recommended; listed because the policy points at it. Not reopening John's decision.

### 6. Add a test

A package-level test that imports `galaxy_test.base.api` without `galaxy-app` installed would stop this recurring. John decided against tests for this PR on 2026-12-26. #24137's new package suite covers it once that lands.
