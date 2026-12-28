Run via Fable 5.2 at high effort.

**Recommendation: keep the scope as now implemented.** Don't expand and don't contract. After the re-scope, `galaxy-test-base` and `galaxy-test-selenium` declare every package they import, apart from the `galaxy.celery` import that #25541 moves into a fixture. Those are the two packages whose clean install fails, and that is the right boundary. The same undeclared-import bug exists in at least nine other packages, so adding `galaxy-selenium` or `galaxy-test-api` here would pick two of many and still not finish the job. Each remaining candidate is better as its own branch, listed under [Follow-ups](#follow-ups).

The branch head changed while I worked, from `dc92076e95a` to `72d6fe79828`. The amended commit already has the three things I'd otherwise have raised outside scope: the new lines sit away from the ends of the lists, so each file conflicts once on `release_26.1` and not twice. The commit message now says `seletools` isn't imported from `release_26.2`. And `galaxy-tool-util-models` carries `>=26.0`. I rechecked the import audit and the merge simulation on `72d6fe79828`, and this report describes that head. The record's merge-forward notes still describe the original scope and need the details under [Merge forward](#merge-forward).

## What I checked

Static analysis of head `72d6fe79828`. Nothing was installed. The worktree has no `.venv`, so two standard-library scripts ran under the system `python3`. They walk the syntax tree of each package's source, list its imports, and map each to the package that owns it through the `packages/*/` symlinks. I built on round 1's audit ([earlier_drafts/1/scope_evaluation.md](earlier_drafts/1/scope_evaluation.md)) and reran the parts this report relies on.

### The two packages on this branch

Every import now has a declaration, with the exceptions that were already designed to be optional.

| Package | Imports | Not declared |
| --- | --- | --- |
| `galaxy-test-base` | `bioblend`, `cwltest`, `galaxy.schema`, `galaxy.tool_util`, `galaxy.tool_util_models`, `galaxy.util`, `galaxy.exceptions` (in `galaxy-util`), `gxformat2`, `jsonschema`, `pydantic`, `pytest`, `referencing`, `requests`, `rocrate`, `typing_extensions`, `yaml` | `galaxy.celery` at `lib/galaxy_test/base/api.py:19`. #25541 moves it into the fixture, beside the guarded one at `api.py:71`. |
| `galaxy-test-selenium` | `galaxy.model`, `galaxy.schema`, `galaxy.selenium`, `galaxy.tool_util`, `galaxy.util`, `galaxy_test.base`, `gxformat2`, `pytest`, `requests`, `selenium`, `seletools`, `yaml` | `galaxy_test.driver`, guarded at `selenium/framework.py:74` and `selenium/conftest.py:11`. The `driver` extra covers it. |

Nothing is declared without being used. `pytest-celery` has no import, but it supplies the `celery_session_app` fixture that `api.py` requests.

The new lines match how other packages write the same requirements: `pydantic>=2.7.4` appears in thirteen other `setup.cfg` files (two as `pydantic[email]`), `typing-extensions` in nine, and `rocrate<0.15.0` in `galaxy-data`. `referencing` and `seletools` are unbounded, and `pinned-requirements.txt` has `referencing==0.36.2` and `seletools==1.5.0`.

### The same bug elsewhere

The audit script flagged about 65 undeclared module-level imports in eleven other packages. Its mapping from import names to package names is approximate, so treat the count as a size estimate. I confirmed these nine packages by hand:

| Package | Imports without declaring |
| --- | --- |
| `galaxy-web-apps` | `galaxy-schema` (154 import lines under `lib/galaxy/webapps`), `galaxy-tool-util-models`, `galaxy-files`, `galaxy-config` |
| `galaxy-app` | `galaxy-schema`, `galaxy-tool-util-models` |
| `galaxy-data` | `galaxy-tool-util-models`, `PyYAML` |
| `galaxy-schema`, `galaxy-objectstore` | `typing-extensions` |
| `galaxy-config` | `pydantic` |
| `galaxy-files` | `requests` |
| `galaxy-selenium` | `seletools` (`lib/galaxy/selenium/has_driver.py:32`), `typing-extensions` (`axe_results.py:7`) |
| `galaxy-test-api` | Eleven packages. See scope 4. |

None of these fails a clean install as far as static analysis shows, except `galaxy-test-api`. `galaxy-navigation` declares `seletools` and never imports it. That is how `galaxy-selenium` gets it.

### Merge forward

I simulated the merge of `72d6fe79828` with `git merge-tree` against `origin/release_26.1` (`5b934b7b518`) and `origin/release_26.2` (`c9e23a9c6d9`).

**`release_26.1`.** Each file conflicts once, on the `gxformat2` line. Keep 26.1's `gxformat2>=0.28.0`. Every other added line merges cleanly and is still needed, because the imports are unchanged there. 26.1 inserted `package_dir = =src` at the end of both lists. The first version of this commit, `dc92076e95a`, added lines at the same spot and conflicted there too. The amended commit doesn't.

**`release_26.2` and `dev`.** Both `setup.cfg` files are deleted there, so each is a modify/delete conflict and the lines go into `pyproject.toml` by hand.

- `packages/test_base/pyproject.toml` needs `galaxy-schema`, `galaxy-tool-util-models`, `pydantic>=2.7.4`, `referencing`, `rocrate<0.15.0` and `typing-extensions`. Every import is still there on `dev`.
- `packages/test_selenium/pyproject.toml` needs `galaxy-schema` only. `lib/galaxy_test/selenium/test_history_multi_view.py` stopped importing `seletools` in `2dbd574933b`. `galaxy-selenium` still imports it there.
- Those branches write `galaxy-tool-util-models` with no bound in every package. Follow them, or keep the floor. See scope 6.

## Scopes considered

### 1. As now implemented (recommended)

Limit `gxformat2` to `<0.25.0` in both packages. Declare `rocrate<0.15.0`, `galaxy-schema`, `galaxy-tool-util-models`, `pydantic>=2.7.4`, `referencing` and `typing-extensions` in `galaxy-test-base`, and `galaxy-schema` and `seletools` in `galaxy-test-selenium`.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes every failing import in the two packages, with #25541.</li><li>The title is now true: both packages declare what they import. A reviewer asking "is that all?" gets a yes for these two.</li><li>Two files, one commit, ten lines.</li><li>Follows John's decision that direct imports must be declared.</li></ul> | <ul><li>`galaxy-selenium`, one dependency down, still gets `seletools` through `galaxy-navigation`. A reviewer may notice.</li><li>`seletools` in `galaxy-test-selenium` has to be dropped again at 26.2.</li><li>Seven lines to carry by hand into `pyproject.toml` at 26.2, where the original scope had two.</li></ul> |

### 2. Contract to the original scope

Go back to `galaxy_test_base_clean_install_26_0_alt_original_scope`: the `gxformat2` limit, `rocrate` and `galaxy-schema` in `galaxy-test-base` only.

| Pros | Cons |
| --- | --- |
| <ul><li>Only lines that change an install result.</li><li>Fork CI already passed on it.</li></ul> | <ul><li>John rejected it: "absolutely this is a bug - please fix it."</li><li>Leaves `referencing` depending on which `jsonschema` the resolver picks.</li></ul> |

Not recommended. A narrower contraction, dropping only `seletools` from `galaxy-test-selenium` because it is unused from 26.2, doesn't hold up either. The import is real on 26.0 and 26.1.

### 3. Also declare what `galaxy-selenium` imports

Add `seletools` and `typing-extensions` to `packages/selenium/setup.cfg`, and perhaps remove `seletools` from `galaxy-navigation`, which doesn't import it.

| Pros | Cons |
| --- | --- |
| <ul><li>Same bug by John's standard, in a dependency of `galaxy-test-selenium`.</li><li>Two lines.</li><li>Explains itself next to the `seletools` line this branch adds.</li><li>The import is on every branch through `dev`.</li></ul> | <ul><li>Changes no install result. `galaxy-navigation` is a hard dependency and declares `seletools`.</li><li>A third file to carry by hand into `pyproject.toml` at 26.2.</li><li>The boundary stops making sense. `galaxy-data` and `galaxy-schema` are also in this package's install and have the same gaps.</li><li>Whether `galaxy-navigation` should keep `seletools` is a small design question of its own.</li></ul> |

<details>
<summary>Why I wouldn't hold the branch for it</summary>

The scope guidance says to expand when torn, and this is the candidate closest to that. I'm not torn, for one reason: the count. The branch's current boundary is "the two packages that don't import after a clean install". Adding `galaxy-selenium` changes it to "those two and one of the nine or more others with the same gap". A reviewer who notices `galaxy-selenium` would notice `galaxy-web-apps` importing `galaxy.schema` in 154 places with no declaration just as easily.

The complete version of this fix is scope 5, and it belongs on `dev`. If John wants the two lines anyway, they are cheap and safe to add. I'd put them in the middle of the list, not at its end, where 26.1 inserted `package_dir`. I didn't test that merge.
</details>

### 4. Make `galaxy-test-api` importable and fully declared

`packages/test_api/setup.cfg` declares `galaxy-test-base`, `pytest`, `python-dateutil`, `requests` and `tuspy`. The package imports eleven more.

| Kind | Packages |
| --- | --- |
| Fail a clean install | `galaxy-app` (`lib/galaxy_test/api/conftest.py:13`, the same `galaxy.celery` import #25541 fixes in `base/api.py`), `galaxy-data` (`test_datasets.py:8`, `test_histories.py:8`, `test_history_contents.py:10`, `test_libraries.py:4`), `galaxy-files` (`test_drs.py:11,15,16`), `galaxy-web-apps` (`test_proxy.py:4`) |
| Installed through `galaxy-test-base` | `galaxy-schema`, `galaxy-tool-util`, `galaxy-tool-util-models`, `galaxy-util`, `jsonschema`, `pydantic`, `PyYAML` |

| Pros | Cons |
| --- | --- |
| <ul><li>A real clean-install failure, on every branch from 26.0 to `dev`.</li><li>The seven installed-anyway lines are the bug this branch fixes, and need no design answer.</li><li>A reviewer of this PR or #25541 may ask about it.</li></ul> | <ul><li>The failing imports need code changes. This branch is packaging metadata, and John split the code fix into #25541.</li><li>Needs a design answer. Either `galaxy-test-api` requires the server packages outright, which makes its `driver` extra pointless, or those imports become lazy.</li><li>Declaring the seven and leaving the four gives a package that is "fully declared" and still can't be collected.</li><li>No clean-install evidence exists for this package.</li></ul> |

Follow-up branch. The metadata lines and the code changes should land together there, so the package goes from broken to working in one PR.

### 5. Declare direct imports in every package, with a check

Fix the roughly 65 gaps across the other packages, and add a check to the package test job so they don't come back.

| Pros | Cons |
| --- | --- |
| <ul><li>The general form of John's rule. It ends the "why this package and not that one" question.</li><li>A check is the only thing that keeps the lists true. `packages/test.sh` installs each package cleanly, but `package-pytest.ini` ignores `galaxy_test/`, and mypy ignores missing imports.</li></ul> | <ul><li>Touches production package metadata for `galaxy-app`, `galaxy-web-apps` and `galaxy-data` on a release branch, with no failure to point at.</li><li>The check is CI tooling, and `dev` has moved these packages to `pyproject.toml`. It belongs there.</li><li>Many of the gaps are optional by design (extras, guarded imports) and need a per-package decision.</li><li>Turns a ten-line fix into a cross-package change.</li></ul> |

Follow-up on `dev`. An import-only test for the two packages on this branch can't pass until #25541 merges, and John decided against tests there.

### 6. Lower bounds on `galaxy-*` dependencies

Give the sibling requirements floors, such as `galaxy-schema>=26.0`. The first Codex review raised this: `populators` imports names that a 25.0 `galaxy-schema` lacks.

| Pros | Cons |
| --- | --- |
| <ul><li>Guards an upgrade in an existing environment, where an old sibling still satisfies an unbounded requirement.</li><li>Precedent for one package: `ad3ea80e749` added `galaxy-tool-util-models>=26.0` to `galaxy-schema`, `galaxy-tool-util` and `galaxy-tool-shed-schema` after exactly that failure.</li></ul> | <ul><li>Of about 85 sibling requirement lines under `packages/`, four carry a bound: those three and `galaxy-tool-util`'s `galaxy-util[template,image-util]>=22.1`. Bounding the rest would be a new convention.</li><li>`release_26.2` and `dev` dropped the `>=26.0` when they moved to `pyproject.toml`, so the precedent doesn't carry forward.</li><li>No reported failure for the test packages.</li></ul> |

Not recommended as a general change. One line is different, and the amended commit already handles it. `galaxy-tool-util-models` is new on this branch, and every other `install_requires` entry for it on 26.0 says `>=26.0`. That floor is also true: `populators.py:119` imports `galaxy.tool_util_models.sample_sheet`, which 25.1 doesn't have. Writing the new line as `galaxy-tool-util-models>=26.0` matches its neighbors and isn't a scope change. `galaxy-schema`, `galaxy-tool-util` and `galaxy-util` stay unbounded, like every other dependent of theirs.

### 7. Other scopes, unchanged from round 1

Round 1's reasoning still holds for each, and none depends on the re-scope.

- **Limit `gxformat2` in `galaxy-app`, `galaxy-web-apps` and the root `pyproject.toml`.** Nothing fails to import there. Only 0.25.0 breaks `galaxy-app`, and a resolver picks it only when told to.
- **Backport the removal of `convert_and_import_workflow` instead of limiting `gxformat2`.** It would run 26.0 against gxformat2 versions its CI never used.
- **Retarget to `release_25.1`.** This branch is only useful with #25541, which John targeted at 26.0.

## Follow-ups

In the order I'd do them:

1. **`galaxy-test-api` clean install.** Move the `galaxy.celery` import in `lib/galaxy_test/api/conftest.py` into the fixture, decide how the six test modules get the server packages, and declare the seven packages it imports through `galaxy-test-base`. Present on every branch from 26.0 to `dev`.
2. **`galaxy-test-selenium` on `release_26.1` and later.** `lib/galaxy_test/selenium/test_workflow_run.py` imports `galaxy.tools.parameters.pagination` there (line 10 on 26.1, line 14 on 26.2 and `dev`). `galaxy.tools` is in `galaxy-app`, which the package doesn't declare, so that module can't be imported without the `driver` extra. It isn't on 26.0, so this branch can't fix it. The same branches declare `gxformat2` in `galaxy-test-selenium` without importing it.
3. **Declare direct imports across the remaining packages, on `dev`, with a check in the package test job.** `galaxy-selenium`'s `seletools` and `typing-extensions` belong here, along with moving `seletools` out of `galaxy-navigation`.
4. **Decide whether sibling `galaxy-*` requirements should carry a release floor.** `release_26.2` and `dev` dropped the three `galaxy-tool-util-models>=26.0` floors that 26.0 has.
