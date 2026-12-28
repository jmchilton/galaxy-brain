Follow-up to 🔀 #25541 - `galaxy-test-base` and `galaxy-test-selenium` declare every package they import, so both import after a clean install.

#25541 made `galaxy_test.base.api` importable without `galaxy-app` and left `galaxy_test.base.populators` for a separate change. This is that change. In a new environment with only the published package:

```console
$ uv pip install galaxy-test-base==26.0.2
$ python -c "import galaxy_test.base.populators"
  File ".../galaxy_test/base/populators.py", line 76, in <module>
    from gxformat2 import (
ImportError: cannot import name 'convert_and_import_workflow' from 'gxformat2'
```

Installing from `release_26.0`, which has #25541, fails the same way. `galaxy_test.selenium.framework` imports the same function itself, and nearly every module in `galaxy-test-selenium` imports `framework`, so 55 of its 56 modules fail the same way.

| Clean install from source, Python 3.12 | `release_26.0` | This branch |
|---|---|---|
| `galaxy-test-base` | 13 of 14 modules import | 14 of 14 |
| `galaxy-test-base` + `galaxy-test-selenium` | 14 of 70 modules import | 70 of 70 |

***Both packages are published to PyPI, and this is what anyone installing them gets. Galaxy's own test runs don't see it because they install from `pinned-requirements.txt`, which has `gxformat2==0.23.0`.***

Three things stop `populators`, one behind the other, and all three are dependency declarations:

- `gxformat2>=0.23.0` has no upper limit, and gxformat2 0.25.0 removed `convert_and_import_workflow`. The resolver picks 0.30.0. Both packages import the function, so both get the limit.
- `rocrate` is imported but not declared.
- `galaxy.schema` is imported but `galaxy-schema` is not declared.

The change is ten lines of `install_requires` in two `setup.cfg` files. Four of them fix the failures above. The other six declare packages the two import directly but receive only because some other dependency happens to need them.

Limiting `gxformat2` was chosen over backporting 26.1's move off the removed function: 26.0 is pinned to and tested with gxformat2 0.23.0, and a backport would have it run against versions its tests never used. `galaxy-test-api` has a clean-install failure of its own that needs code changes, and is left for a separate PR.

***Only the two test packages get the `gxformat2<0.25.0` limit. `galaxy-app`, `galaxy-web-apps` and the root `pyproject.toml` keep `gxformat2>=0.23.0`: they don't use the removed function. The limit reaches `galaxy-app` only through its `test` extra, which requires `galaxy-test-base`.***

***The limit is for 26.0 only. `release_26.1` no longer uses the removed function and requires `gxformat2>=0.28.0`, so the merge forward keeps 26.1's line.***

<details><summary>The six lines that change no install result</summary>

| Package | Declared here | Imported at | Installed today through |
|---|---|---|---|
| `galaxy-test-base` | `galaxy-tool-util-models>=26.0` | `populators.py` | `galaxy-tool-util` |
| `galaxy-test-base` | `pydantic>=2.7.4` | `populators.py` | `galaxy-tool-util` |
| `galaxy-test-base` | `referencing` | `json_schema_utils.py` | `jsonschema`, from 4.18 |
| `galaxy-test-base` | `typing-extensions` | `api.py`, `populators.py` | `galaxy-util` |
| `galaxy-test-selenium` | `galaxy-schema` | `test_workflow_landing.py` | `galaxy-data` |
| `galaxy-test-selenium` | `seletools` | `test_history_multi_view.py` | `galaxy-navigation` |

`galaxy-tool-util-models` carries `>=26.0` because `populators` imports `galaxy.tool_util_models.sample_sheet`, which 25.1 doesn't have, and because the three other `install_requires` entries for it on 26.0 (`galaxy-schema`, `galaxy-tool-util`, `galaxy-tool-shed-schema`) use that bound. `pydantic>=2.7.4` and `rocrate<0.15.0` are the bounds the sibling packages already use.

</details>

<details><summary>Merging forward</summary>

- **`release_26.1`**: each file conflicts once, on its `gxformat2` line. Keep 26.1's `gxformat2>=0.28.0`. Every other line merges cleanly and is still needed there.
- **`release_26.2` and `dev`**: the two `setup.cfg` files are gone, so the lines go into `pyproject.toml` by hand. `packages/test_base/pyproject.toml` needs `galaxy-schema`, `galaxy-tool-util-models`, `pydantic>=2.7.4`, `referencing`, `rocrate<0.15.0` and `typing-extensions`. `packages/test_selenium/pyproject.toml` needs only `galaxy-schema`; the `seletools` import is gone there.

The new lines are placed away from the `gxformat2` line and the end of each list, which is where 26.1 edited, to keep the 26.1 conflict to one hunk per file.

</details>

## Risks

Risks are minimal - this change doesn't lock Galaxy into particular difficult to change choices (a two-way door). It edits the dependency lists of two test-support packages; Galaxy's own test runs install from `pinned-requirements.txt`, which already has `gxformat2==0.23.0` and `rocrate==0.14.2`.

<details><summary>Risk Details</summary>

- An environment that installs `galaxy-test-base` 26.0 next to something that needs `gxformat2>=0.25` will no longer resolve. Today it resolves and `populators` fails to import.
- `packages/test.sh` installs `galaxy-app[test]` and the other packages' `test` extras into new environments, so those package test runs now resolve a gxformat2 below 0.25. That is closer to the pinned 0.23.0.
- `galaxy-schema` has no lower bound, like nearly every sibling `galaxy-*` requirement on 26.0. Upgrading the test package in an environment that holds a 25.0 `galaxy-schema` would keep it, and `populators` would fail to import.

</details>

<details><summary>Risk Review Advice</summary>

The `gxformat2` upper limit is the one line that can turn a working resolution into a failing one, so it deserves the look: check that nothing else you install with the 26.0 test packages needs gxformat2 0.25 or later. Whoever merges forward should read the notes above before resolving the 26.1 conflict.

</details>

## Context

Builds on 🔀 #25541, which fixed the `galaxy.celery` import; a working clean install needs both. Alternative kept on 🌿[`galaxy_test_base_clean_install_26_0_alt_original_scope`](https://github.com/jmchilton/galaxy/tree/galaxy_test_base_clean_install_26_0_alt_original_scope) - only the four lines a clean install fails without. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>Keep as implemented: the two packages whose clean install fails now declare everything they import.</summary>

Seven scopes were weighed, including going back to the four failing lines only, also fixing `galaxy-selenium` or `galaxy-test-api`, declaring direct imports in every package with a CI check, and adding lower bounds to sibling `galaxy-*` requirements. An import audit of both packages found nothing undeclared apart from imports that are guarded and covered by the `driver` extra, and nothing declared but unused. At least nine other packages import something they don't declare; none of those fails a clean install except `galaxy-test-api`, which needs code changes and is a follow-up of its own.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/galaxy_test_base_clean_install_26_0/scope_evaluation/). Run via Fable 5.2 at high effort.

</details>

### ✅ Second Frontier Model Review

<details><summary>Two version-bound findings; one fixed, one left as the existing convention.</summary>

- Fixed: `galaxy-tool-util-models` had no bound and now carries `>=26.0`.
- Not changed: `galaxy-schema` has no lower bound. No package on 26.0 bounds it, so this is listed under Risks instead.

The reviewer's sandbox failed to start, so it read the commit and surrounding code through GitHub and ran no installs.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/galaxy_test_base_clean_install_26_0/codex_review/). Run via gpt-6.3-astra at none effort.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>None needed.</summary>

The branch is one commit that changes only `install_requires` in two files. Splitting the six lines that change no install result into a leading commit was considered and rejected: they are the same fix, and the split makes no merge easier.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/galaxy_test_base_clean_install_26_0/baseline_refactor/). Run via Fable 5.2 at high effort.

</details>

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All six items pass.</summary>

- [x] What does the user see when it fails? A missing or too-loose requirement is an `ImportError` when a test first imports `galaxy_test.base.populators`; a too-tight one is a resolver error from `pip` or `uv` at install time.

  <details>
  <summary>What each failure looks like</summary>

  Clean Python 3.12 installs of `9e38c06f418` and its base `69b4e6e6df5`, with the `galaxy-*` dependencies from the same source tree. The install itself succeeds in every row.

  | Install | gxformat2 | Result |
  | --- | --- | --- |
  | `galaxy-test-base`, base | 0.30.0 | `populators`: `ImportError: cannot import name 'convert_and_import_workflow' from 'gxformat2'` |
  | `galaxy-test-base`, base, `gxformat2<0.25` added by hand | 0.24.0 | `populators`: `ModuleNotFoundError: No module named 'rocrate'` |
  | `galaxy-test-base` and `galaxy-test-selenium`, base | 0.30.0 | the same `convert_and_import_workflow` error from `populators` and `selenium.framework` |
  | `galaxy-test-base`, branch | 0.24.0 | all 14 `galaxy_test.base` submodules import |
  | `galaxy-test-base` and `galaxy-test-selenium`, branch | 0.24.0 | those 14 import, plus `framework`, `test_workflow_landing` and `test_history_multi_view` |

  With the new limit, anyone who also needs `gxformat2>=0.25` can't install 26.0's `galaxy-test-base`: "galaxy-test-base==26.0.3.dev0 depends on gxformat2>=0.23.0,<0.25.0 ... your requirements are unsatisfiable". Before, that combination installed and then failed on import.

  `galaxy-schema` has no lower bound, so an environment that already holds an old copy would keep it and could still get an `ImportError`. That wasn't tested here.
  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? N/A, no tests are added; a unit test would only restate `setup.cfg`.
- [x] Are baseline tests in their own leading commits (if applicable)? N/A
- [x] Are the comments free of excess archeology? Yes, the diff adds no comments.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/galaxy_test_base_clean_install_26_0/pr_checklist/). Run via Opus 5.6 at medium effort.

</details>

## How to test the changes?

- [x] Instructions for manual testing are as follows:
  <details><summary>Clean-install steps</summary>

  1. Export the branch somewhere outside a checkout, e.g. `git archive HEAD packages lib/galaxy lib/galaxy_test client/src/utils/navigation LICENSE.txt | tar -x -C /tmp/gx`.
  2. `uv venv /tmp/venv && uv pip install --python /tmp/venv/bin/python /tmp/gx/packages/test_base /tmp/gx/packages/test_selenium`.
  3. From `/`, run `/tmp/venv/bin/python -c "import galaxy_test.base.populators, galaxy_test.selenium.framework"`; it succeeds.
  4. Repeat with `release_26.0`; step 3 raises the `ImportError` above.

  </details>

## License
- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
