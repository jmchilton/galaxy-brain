Run via Fable 5.2 at high effort.

# Re-scope review: galaxy_test_base_clean_install_26_0

Reviewed commit `dc92076e95a` on `release_26.0` `b375db4677e` (`git diff b375db4677e...HEAD`): `packages/test_base/setup.cfg` and `packages/test_selenium/setup.cfg`. Static analysis only; nothing was installed and nothing in the worktree was edited. Newer branches were read from the local `origin/*` refs as fetched (`release_26.1` `5b934b7b518`, `release_26.2` `c9e23a9c6d9`, `dev` `395f2e4ecab`); I did not fetch.

**Verdict.** The dependency lines are right: every direct non-stdlib import in the two source trees is now declared, the names and bounds match sibling packages and the pins, and the DAG order holds. No security-sensitive finding. Two things need fixing in words, not in `setup.cfg`: the commit message's last paragraph is wrong about `seletools`, and the record's "Merge forward" section doesn't cover the new lines. One small question on the `galaxy-tool-util-models` floor is already half-answered in the working tree.

**The working tree changed during the review.** At 17:30 UTC `packages/test_base/setup.cfg` gained an uncommitted edit, not mine: `galaxy-tool-util-models` became `galaxy-tool-util-models>=26.0`. HEAD and the pushed branch still have the unversioned line. See finding 3.

## Findings, ranked

### 1. Commit message: `seletools` does not carry to `release_26.2` or `dev` (medium)

The last paragraph of `dc92076e95a` says "every added line except the `gxformat2` limit should survive the merge forward". That is false for `packages/test_selenium/setup.cfg:28` (`seletools`):

- `origin/release_26.1` still imports it: `lib/galaxy_test/selenium/test_history_multi_view.py:1` and, inside a test, `test_history_pages.py:349`.
- `origin/release_26.2` and `origin/dev` have no `seletools` import anywhere under `lib/galaxy_test/selenium` (grep of an extracted tree, and the AST import list below).

"Survive" also reads as if the lines merge on their own. They don't past 26.1 (finding 2). Suggested wording: "release_26.1 no longer uses `convert_and_import_workflow`, so there only the `gxformat2` limit is dropped. release_26.2 and dev also no longer import `seletools`."

The rest of the message matches the diff and the code:

- `populators.py:76-79` and `selenium/framework.py:24-27` import `convert_and_import_workflow` and `ImporterGalaxyInterface`. In a local gxformat2 clone, `gxformat2/__init__.py` has `convert_and_import_workflow` at tags 0.23.0 and 0.24.0 and not at 0.25.0 or later; `gxformat2/interface.py` is missing only at 0.25.0. So `<0.25.0` is the right cut.
- `rocrate` (`populators.py:86`) and `galaxy.schema` (`populators.py:92,96`) were undeclared and nothing declared pulls them in.
- The "installed because something else depends on them" list is accurate: `galaxy-tool-util-models` and `pydantic` through `galaxy-tool-util` (`packages/tool_util/setup.cfg:17,23`), `typing-extensions` through `galaxy-util` (`packages/util/setup.cfg:25`), `referencing` through `jsonschema`, `galaxy-schema` through `galaxy-data` (`packages/data/setup.cfg:19`), `seletools` through `galaxy-selenium` then `galaxy-navigation` (`packages/navigation/setup.cfg:23`).

### 2. Record "Merge forward" is out of date for the new lines (medium)

No newer branch declares any of the eight added lines. `origin/release_26.1` `setup.cfg`, and `origin/release_26.2` / `origin/dev` `pyproject.toml`, for both packages, list only what `release_26.0` had before this branch (plus their own `gxformat2` floor). All the base imports behind the six `test_base` lines still exist on all three branches.

**Into `release_26.1`** (`git merge-tree --write-tree origin/release_26.1 HEAD`, in memory): both files conflict, each in two hunks, not one.

| File | Hunk | 26.1 side | Branch side | Resolution |
|---|---|---|---|---|
| `test_base/setup.cfg` | 1 | `gxformat2>=0.28.0` | `gxformat2>=0.23.0,<0.25.0` + `pydantic>=2.7.4` | keep 26.1's `gxformat2`, **add** `pydantic>=2.7.4` |
| `test_base/setup.cfg` | 2 | `package_dir =` / `=src` / `packages = find_namespace:` | `referencing` / `typing-extensions` / `packages = find:` | the two dependency lines, then 26.1's three lines |
| `test_selenium/setup.cfg` | 1 | `gxformat2>=0.28.0` | `gxformat2>=0.23.0,<0.25.0` | keep 26.1's |
| `test_selenium/setup.cfg` | 2 | `package_dir =` / `=src` | `seletools` | `seletools`, then 26.1's two lines |

Taking either side whole is wrong in three of the four hunks: "theirs" drops `pydantic`, `referencing`, `typing-extensions` or `seletools`; "ours" drops 26.1's `src` layout and breaks the build. `galaxy-schema` (both files), `galaxy-tool-util-models` and `rocrate<0.15.0` merge cleanly.

**Into `release_26.2` and `dev`**: both `setup.cfg` files are modify/delete conflicts (`git merge-tree` against `origin/release_26.2`). Nothing reaches `pyproject.toml` unless added by hand:

- `packages/test_base/pyproject.toml`: `galaxy-schema`, `galaxy-tool-util-models`, `pydantic>=2.7.4`, `rocrate<0.15.0`, `referencing`, `typing-extensions`. Sibling bounds there are unchanged (`packages/data/pyproject.toml` has `rocrate<0.15.0`, everything uses `pydantic>=2.7.4`).
- `packages/test_selenium/pyproject.toml`: `galaxy-schema` only (imported at `test_workflow_landing.py`, and `galaxy.schema.fetch_data` too on 26.2). Not `seletools`.

There is a precedent for exactly this loss. `ad3ea80e749` ("Pin galaxy-tool-util-models to current minor version in dependents", 2026-06-10) added `>=26.0` to three `setup.cfg` files; it is an ancestor of `release_26.2` and `dev`, yet `packages/{schema,tool_util}/pyproject.toml` there say plain `"galaxy-tool-util-models"`, and `git log -S'galaxy-tool-util-models>=26.0'` finds no `pyproject.toml` that ever had it. Whoever merges 26.1 into 26.2 will most likely resolve modify/delete by deleting. The record should plan a small follow-up PR against `release_26.2` rather than rely on the merge.

`packages/packages_by_dep_dag.txt` has the same relevant order on all three newer branches (`tool_util_models` 1, `schema` 8, `test_base` 12, `test_selenium` 23), so no DAG edit is needed anywhere.

Also stale in `index.md`, presumably already on the coordinator's list: Status names head `66994016600`, Scope lists only the first three lines, "Open scope question" is now decided, and the hardening links point at files moved to `earlier_drafts/1/`.

### 3. `galaxy-tool-util-models` has no floor at HEAD (low)

`packages/test_base/setup.cfg:19` at `dc92076e95a` is unversioned. The three 26.0 siblings that depend on it use `>=26.0` (`packages/schema/setup.cfg:17`, `packages/tool_shed_schema/setup.cfg:17`, `packages/tool_util/setup.cfg:17`, from `ad3ea80e749`), and there is a concrete reason here too: `galaxy.tool_util_models.sample_sheet` (`lib/galaxy_test/base/populators.py:119`) exists at `v26.0.0` and not at `v25.1.0`.

The uncommitted working-tree edit makes it `>=26.0`. That is correct and consistent; commit it (and rerun whatever evidence the head needs) or revert it, so the tree, HEAD and the fork agree. Effect on a fresh install is nil, since `galaxy-tool-util` already requires `>=26.0`; it only matters when upgrading an existing environment, and `galaxy-tool-util`, `galaxy-util` and `galaxy-schema` remain unversioned as everywhere else in `packages/`. On 26.2/dev the siblings are unversioned (the lost fix above); either form is fine there.

### 4. Optional: where `referencing` and `typing-extensions` sit (low, take or leave)

`packages/test_base/setup.cfg:31-32` append the two lines after the already out-of-order `jsonschema`, directly above `packages = find:`. That adjacency is what produces hunk 2 against 26.1's `package_dir` change. Placing them above `jsonschema` (for example alphabetically: `referencing` before `requests`, `typing-extensions` after `rocrate`) merges cleanly; I checked with `git merge-file` on scratch copies, leaving only the `gxformat2`/`pydantic` hunk. `seletools` in `test_selenium` can't avoid its hunk without going out of order (it sorts after `selenium`). Since the merge needs a hand resolution anyway, this only removes the hunk where a wrong pick breaks the `src` layout. Not worth reopening the branch for on its own; worth doing if finding 3 reopens it.

## Checked and found fine

**Every direct import is declared.** AST walk of all `.py` files under `lib/galaxy_test/base` and `lib/galaxy_test/selenium` at HEAD, top-level and nested, mapped to the owning package through `packages/*/galaxy*/` symlinks. No dynamic imports or `pytest_plugins` strings; no module needs a stdlib newer than 3.10.

| `galaxy-test-base` import | First site | Declared as (`packages/test_base/setup.cfg`) |
|---|---|---|
| `bioblend` | `populators.py:75` | `bioblend` :21 |
| `cwltest` | `populators.py:72` | `cwltest>=…` :22 |
| `gxformat2` | `populators.py:76` | `gxformat2>=0.23.0,<0.25.0` :23 |
| `pydantic` (`BaseModel`, `UUID4`) | `populators.py:81` | `pydantic>=2.7.4` :24 (new) |
| `pytest` | `api.py:15` | `pytest` :25 |
| `yaml` | `populators.py:74` | `PyYAML` :27 |
| `requests` | `api.py:16` | `requests` :28 |
| `rocrate` | `populators.py:86` | `rocrate<0.15.0` :29 (new) |
| `jsonschema` | `json_schema_utils.py:9` | `jsonschema` :30 |
| `referencing` | `json_schema_utils.py:10,14` | `referencing` :31 (new) |
| `typing_extensions` (`Protocol`, `Self`, `TypedDict`) | `api.py:17`, `populators.py:87` | `typing-extensions` :32 (new) |
| `galaxy.schema` | `populators.py:92,96` | `galaxy-schema` :17 (new) |
| `galaxy.tool_util.{client,cwl,verify}` | `populators.py:102-112` | `galaxy-tool-util` :18 |
| `galaxy.tool_util_models` | `populators.py:117-119` | `galaxy-tool-util-models` :19 (new) |
| `galaxy.util`, `galaxy.exceptions` | `env.py:11`, `api_asserts.py:12` | `galaxy-util` :20 (ships both) |
| `galaxy.celery` | `api.py:19`, `api.py:71` | ignored: #25541 |

`pytest-celery` (:26) is not imported but supplies the `celery_session_app` / `celery_session_worker` fixtures `api.py` requests.

| `galaxy-test-selenium` import | First site | Declared as (`packages/test_selenium/setup.cfg`) |
|---|---|---|
| `galaxy.model.unittest_utils` | `test_history_dataset_state.py:1` | `galaxy-data` :17 |
| `galaxy.schema` | `test_workflow_landing.py:3` | `galaxy-schema` :18 (new) |
| `galaxy.tool_util.verify` | `framework.py:45` | `galaxy-tool-util` :19 |
| `galaxy.selenium.*` | `framework.py:31` | `galaxy-selenium` :20 |
| `galaxy_test.base.*` | `framework.py:53` | `galaxy-test-base` :21 |
| `galaxy.util.*` | `framework.py:46` | `galaxy-util` :22 |
| `gxformat2` | `framework.py:24` | `gxformat2>=0.23.0,<0.25.0` :23 |
| `pytest` | `conftest.py:3` | `pytest` :24 |
| `yaml` | `framework.py:23` | `PyYAML` :25 |
| `requests` | `framework.py:22` | `requests` :26 |
| `selenium` | `framework.py:29` | `selenium!=…` :27 |
| `seletools` | `test_history_multi_view.py:1` | `seletools` :28 (new) |
| `galaxy_test.driver` | `framework.py:74` (`try`), `conftest.py:11` (in fixture) | optional `driver` extra |

**Requirement names and bounds.**

- `galaxy-schema`, `galaxy-tool-util-models`: exact `name =` values in `packages/schema/setup.cfg` and `packages/tool_util_models/setup.cfg`. Unversioned `galaxy-schema` matches `packages/data/setup.cfg:19` and `packages/tours/setup.cfg:18`.
- `pydantic>=2.7.4`: identical to nine siblings; only `data` and `schema` add `[email]`, which `test_base` doesn't use. Root `pyproject.toml:80` has `pydantic[email]>=2.7.4`.
- `rocrate<0.15.0`: identical to `packages/data/setup.cfg:46` and root `pyproject.toml:98`.
- `typing-extensions`: unversioned in every sibling and root `pyproject.toml:111`; `Self` is the newest name used.
- `referencing`: no sibling or root entry to match; nothing else under `lib/galaxy` imports it. `Registry`, `Resource.from_contents`, `with_resources`, `NoSuchResource` are in every release `jsonschema` can pull in, so no floor is needed.
- `seletools`: unversioned in `packages/navigation/setup.cfg:23` and root `pyproject.toml:156`.

**Pins.** `lib/galaxy/dependencies/pinned-requirements.txt`: `gxformat2==0.23.0` (:106), `pydantic==2.12.5` (:203), `referencing==0.36.2` (:238), `rocrate==0.14.2` (:249), `typing-extensions==4.15.0` (:288). `pinned-test-requirements.txt:152`: `seletools==1.5.0`. All inside the new bounds.

**Resolver.** On 26.0 only `app`, `web_apps`, `test_base` and `test_selenium` declare `gxformat2`, the first two as `>=0.23.0`, so the cap intersects to 0.23.x–0.24.x with no conflict. Nothing in `test_base`'s `galaxy-*` closure (`schema`, `tool_util`, `tool_util_models`, `util`) declares `gxformat2` on any branch through `dev`, so newer PyPI releases of those can't collide with the cap. For `test_selenium`, the unversioned `galaxy-test-base` means the cap makes a resolver choose a 26.0.x `galaxy-test-base` (26.1+ need `gxformat2>=0.28.0`), which is the desired outcome; `packages/test.sh` installs siblings from the index, so the package CI job exercises this.

**DAG.** A script over all `packages/*/setup.cfg` checked each `galaxy-*` requirement against `packages/packages_by_dep_dag.txt`. `test_base` (line 12) follows `tool_util_models` (1), `util` (2), `schema` (8), `tool_util` (10); `test_selenium` (23) follows `schema` (8), `test_base` (12), `data` (16), `selenium` (17). The only violations are the existing `driver` extras of `test_api` and `test_selenium` pointing at `test_driver` (31), which the ordered install never requests. `packages_for_pulsar_by_dep_dag.txt` doesn't include either package.

**Package data.** `packages/test_base/MANIFEST.in` grafts `galaxy_test/base/data/` and `galaxy_test/base/schemas/`, so the vendored schemas `json_schema_utils.py` reads ship.

## Outside this branch (no action here)

- `packages/test_base/setup.cfg:30`: `jsonschema` has no floor, but `json_schema_utils.py:57,64` passes `registry=`, which needs jsonschema 4.18 or later. Existing line; a fresh resolve always picks a new enough release.
- From `release_26.1` on, `lib/galaxy_test/selenium/test_workflow_run.py` imports `galaxy.tools.parameters.pagination` at module level (line 10 on 26.1, 14 on 26.2/dev). That is `galaxy-app`, which `galaxy-test-selenium` doesn't declare. Same family as the `galaxy-test-api` item in the first scope evaluation.
- From `release_26.1` on, nothing under `lib/galaxy_test/selenium` imports `gxformat2`, yet the package still declares it (`>=0.28.0`, then `>=0.30.0`). Harmless.
