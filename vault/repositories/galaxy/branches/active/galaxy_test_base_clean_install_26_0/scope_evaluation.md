Run via Fable 5.2 at high effort.

**Recommendation: expand, slightly.** Add four lines to `packages/test_base/setup.cfg` for packages `galaxy_test.base` imports at module level but doesn't declare: `galaxy-tool-util-models`, `pydantic>=2.7.4`, `typing-extensions` and `referencing`. All four arrive today through other dependencies, so no clean-install result changes. They make the commit title true for `galaxy-test-base`, cost no extra merge conflict, and are needed on every branch through `dev`. Everything else stays as implemented: the `gxformat2` limit belongs only in the two test packages, and `galaxy-test-selenium` needs nothing more. If John would rather not reopen a green one-commit branch for lines that change nothing observable, keeping it as is loses nothing a user can see.

The audit also answers the open question from #25541's polish debrief. `galaxy-test-api` has real clean-install failures of the same kind, but fixing them takes code changes and a design decision, so that is a separate branch (scope 3).

## What I checked

Static analysis only; nothing was installed. An AST walk listed every import under `lib/galaxy_test/{base,selenium,api,driver}`, `lib/galaxy/selenium` and `lib/galaxy/navigation`, and mapped each to the package that owns it through the `packages/*/` symlinks. The worktree has no `.venv`, so the two standard-library-only scripts ran under the system `python3`.

**Undeclared direct imports in the two packages on this branch.** None fails a clean install; each is installed by a declared dependency.

| Package | Import | Where | Arrives through |
| --- | --- | --- | --- |
| `galaxy-test-base` | `galaxy.tool_util_models` | `lib/galaxy_test/base/populators.py:117-119` | `galaxy-tool-util`, `galaxy-schema` |
| `galaxy-test-base` | `pydantic` | `lib/galaxy_test/base/populators.py:81` | `galaxy-tool-util`, `galaxy-schema` |
| `galaxy-test-base` | `typing_extensions` | `lib/galaxy_test/base/api.py:17`, `populators.py:87` | `galaxy-util` |
| `galaxy-test-base` | `referencing` | `lib/galaxy_test/base/json_schema_utils.py:10,14` | `jsonschema` 4.18 or later; the requirement has no floor |
| `galaxy-test-selenium` | `galaxy.schema` | `lib/galaxy_test/selenium/test_workflow_landing.py:3` | `galaxy-data`, `galaxy-test-base` |
| `galaxy-test-selenium` | `seletools` | `lib/galaxy_test/selenium/test_history_multi_view.py:1` | `galaxy-selenium`, then `galaxy-navigation` |

Deliberately optional and left alone: `galaxy.celery` inside the celery fixture (`api.py:71`; #25541 moves the module-level import at `api.py:19` there too), and `galaxy_test.driver` (`selenium/framework.py:74` inside `try`, `selenium/conftest.py:11` inside the fixture; the `driver` extra covers it). Neither package has dynamic imports or `pytest_plugins` strings.

**Other packages.**

| Package | Finding |
| --- | --- |
| `galaxy-test-api` | Fails without the `driver` extra. `lib/galaxy_test/api/conftest.py:13` imports `galaxy.celery` at module level (`galaxy-app`), so nothing in the package can be collected. Six of 48 test modules also import server packages: `galaxy.model.unittest_utils` (`galaxy-data`) at `test_datasets.py:8`, `test_histories.py:8`, `test_history_contents.py:10`, `test_libraries.py:4`; `galaxy.files` (`galaxy-files`) at `test_drs.py:11,15,16`; `galaxy.webapps` (`galaxy-web-apps`) at `test_proxy.py:4`. The same `conftest.py` import is on `v26.0.2`, `release_26.1` and `dev`. No `gxformat2` import. |
| `galaxy-test-driver` | Clean. Its only undeclared import is `uvicorn`, lazy at `lib/galaxy_test/driver/driver_util.py:519-520`, installed by `galaxy-web-apps`. |
| `galaxy-selenium` | No failure. `seletools` is imported at `lib/galaxy/selenium/has_driver.py:32` but declared by `galaxy-navigation`, which doesn't import it. `typing_extensions` (`axe_results.py:7`) comes through `galaxy-util`. `pyvirtualdisplay` (`driver_factory.py:14`) and `IPython` (`jupyter_context.py:14`) are guarded. |

**The `gxformat2` limit elsewhere.** The record's claim holds. I read the gxformat2 wheels for 0.23.0 through 0.30.0.

- `convert_and_import_workflow` exists in 0.23.0 and 0.24.0 only. On this branch only `populators.py:77` and `selenium/framework.py:25` import it.
- `galaxy-app` (`lib/galaxy/managers/workflows.py:17-25`) imports `from_galaxy_native`, `ImportOptions`, `python_to_workflow`, `abstract.from_dict`, `cytoscape.to_cytoscape`, `interface.ImporterGalaxyInterface` and `yaml.ordered_dump`. All exist in 0.26.0 through 0.30.0. Only 0.25.0 lacks `gxformat2/interface.py`.
- `galaxy-web-apps` imports only `gxformat2.yaml` (`api/workflows.py:23`, `services/wes.py:17`), present in every version.
- `pinned-requirements.txt` has `gxformat2==0.23.0` and `rocrate==0.14.2`, inside the new bounds. The root `pyproject.toml` needs nothing.

This is import-level evidence. Whether 26.0's `galaxy-app` converts workflows correctly with gxformat2 0.27 or later is untested: 26.0 CI runs 0.23.0, and upstream excluded 0.25.0 and 0.26.0 on 26.1 for conversion regressions (`607d2fc1df6`, gxformat2#204).

**Merge forward.** A three-way merge of both files into `origin/release_26.1` conflicts once per file, on the `gxformat2` line; `galaxy-schema` and `rocrate` merge cleanly. The record misses the next step: `release_26.2` and `dev` have no `setup.cfg` for these packages. `packages/test_base/setup.cfg` will then be a modify/delete conflict, and its new lines must be added by hand to `packages/test_base/pyproject.toml`.

**Sibling packages from PyPI.** `galaxy-schema`, `galaxy-tool-util` and `galaxy-util` are unbounded, and PyPI's latest is 26.1.2. All 153 `galaxy.*` and `galaxy_test.*` names the two packages import on this branch resolve in the `v26.1.2` tree, so an install from PyPI should import as the from-source one does. The limit also has a useful side effect: `galaxy-test-base`, `galaxy-app` and `galaxy-web-apps` 26.1.x need `gxformat2>=0.27.0`, so installing `galaxy-test-selenium` 26.0.x now makes the resolver choose their 26.0.x releases.

## Scopes considered

### 1. As implemented

Limit `gxformat2` to `<0.25.0` in `galaxy-test-base` and `galaxy-test-selenium`, and declare `rocrate<0.15.0` and `galaxy-schema` in `galaxy-test-base`. With #25541, every `galaxy_test.base` module and `galaxy_test.selenium.framework` import from a clean install.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes every import that fails; the audit found no others in the two packages.</li><li>Four lines, already pushed, fork CI green.</li><li>Matches John's decisions on the split and on `rocrate`.</li></ul> | <ul><li>The title says the packages' imports are declared, yet six direct imports still rely on other packages' requirements.</li><li>`referencing` depends on which `jsonschema` the resolver picks.</li></ul> |

### 2. Also declare the rest of what `galaxy-test-base` imports (recommended)

Scope 1 plus `galaxy-tool-util-models`, `pydantic>=2.7.4`, `typing-extensions` and `referencing` in `packages/test_base/setup.cfg`.

| Pros | Cons |
| --- | --- |
| <ul><li>Every module-level import of the package is then declared; a reviewer asking "is that all?" gets a yes.</li><li>No new merge conflict: the file already conflicts on both steps forward.</li><li>The same imports exist on `release_26.1`, `release_26.2` and `dev`, so the lines are wanted there too.</li><li>Other packages declare the same things directly (`galaxy-tool-util` lists `pydantic` and `typing-extensions`; `galaxy-schema` lists `galaxy-tool-util-models`).</li></ul> | <ul><li>Changes no install or import result.</li><li>Reopens a branch that is one green commit; the clean-install evidence has to be rerun on the new head.</li><li>Four more lines to carry by hand into `pyproject.toml` on 26.2.</li></ul> |

<details>
<summary>Why not the two `galaxy-test-selenium` lines as well</summary>

`galaxy.schema` and `seletools` are imported by individual test modules, not by `framework.py` or `conftest.py`. Declaring them would change `packages/test_selenium/setup.cfg` on 26.1 beyond the `gxformat2` line, which adds a second modify/delete conflict going into 26.2. John can add them for consistency; I'd leave them.
</details>

### 3. Make `galaxy-test-api` importable too

Move the `galaxy.celery` import in `lib/galaxy_test/api/conftest.py` into `celery_parameters` (line 116), as #25541 does for `base/api.py`, and deal with the six test modules that import server packages.

| Pros | Cons |
| --- | --- |
| <ul><li>A real failure of the same kind, on every branch from 26.0 to `dev`.</li><li>By the static audit, the `conftest.py` change alone would leave 42 of 48 test modules importable without the server packages.</li><li>A reviewer of either PR may ask about it.</li></ul> | <ul><li>Needs code changes; this branch is packaging metadata, and John split the code fix into #25541.</li><li>Needs a design answer: either `galaxy-test-api` requires `galaxy-data` outright, as `galaxy-test-selenium` does, or those imports become lazy. `test_proxy.py:4` needs `galaxy-web-apps`, which would make the `driver` extra pointless.</li><li>No clean-install evidence exists for this package.</li></ul> |

Recommended as the next branch. The `conftest.py` move could instead join #25541, since #23525 introduced both imports; that is John's call.

### 4. Limit or exclude `gxformat2` in `galaxy-app`, `galaxy-web-apps` and the root `pyproject.toml`

Add `<0.25.0`, or `!=0.25.0,!=0.26.0` as upstream did on 26.1, wherever `gxformat2>=0.23.0` appears.

| Pros | Cons |
| --- | --- |
| <ul><li>All four packages would state the range 26.0 is tested with.</li><li>Upstream precedent: `607d2fc1df6` changed all four packages and `pyproject.toml` together.</li></ul> | <ul><li>Nothing fails to import: only 0.25.0 breaks `galaxy-app`, and a resolver picks it only when told to.</li><li>Changes production package metadata on a release branch without evidence of a fault.</li><li>Three more files conflict on 26.1.</li></ul> |

Not recommended. The untested runtime behavior noted above is the one thing that could change this, and it needs 26.0's workflow API tests run against a current gxformat2, which is a separate investigation.

### 5. Add a packaging check

An import test under `test/unit/test_base/`, which the "Test Galaxy packages" job would run in a fresh environment.

| Pros | Cons |
| --- | --- |
| <ul><li>Would have caught all of this. `packages/test.sh` installs each package cleanly, but `package-pytest.ini` passes `--ignore=galaxy_test/`, mypy ignores missing imports, and the two existing tests import only `decorators` and `api_asserts`.</li><li>Tests a real install, so it doesn't restate `setup.cfg`.</li></ul> | <ul><li>Cannot pass here: `api.py:19` still imports `galaxy.celery` until #25541 merges.</li><li>`packages/test_selenium` has no `tests` directory to put one in.</li><li>#24137's package suite covers this on `dev`, and John decided against tests for #25541.</li></ul> |

Not recommended for this branch.

### 6. Other scopes, not recommended

- **Stop using `convert_and_import_workflow` on 26.0 instead of limiting `gxformat2`** (backport part of `96599da3def`). It would avoid the 26.1 conflict, but it runs 26.0 against gxformat2 versions its CI never used.
- **Pin sibling `galaxy-*` packages to the 26.0 series.** No package in the tree does this, and the name check against `v26.1.2` found nothing missing.
- **Declare `seletools` in `galaxy-selenium`.** It is the same kind of gap, in a package this branch doesn't touch, and nothing fails.
- **Retarget to `release_25.1`.** It has the unbounded `gxformat2` and the same imports, but this branch is only useful with #25541, which John targeted at 26.0.
