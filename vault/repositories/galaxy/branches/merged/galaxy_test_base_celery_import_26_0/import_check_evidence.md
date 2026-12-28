# Import check from the published package

Run by hand on 2026-12-26 during hardening, in a throwaway Python 3.12 virtual environment that had no Galaxy checkout on its path. Evidence for the PR description; no test was added (John's decision).

## The bug and the fix

```console
$ uv pip install galaxy-test-base==26.0.2
$ uv pip list | grep -i -E "^galaxy|celery"
celery                    5.7.0
galaxy-test-base          26.0.2
galaxy-tool-util          26.1.2
galaxy-tool-util-models   26.1.2
galaxy-util               26.1.2
pytest-celery             1.3.0
$ python -c "import galaxy_test.base.api"
  File ".../site-packages/galaxy_test/base/api.py", line 17, in <module>
    from galaxy.celery import CELERY_APP_DEFAULTS
ModuleNotFoundError: No module named 'galaxy.celery'
```

Then the package built from this branch (`7c166e1b963`), installed over the published one with its dependencies left alone:

```console
$ uv build --wheel packages/test_base        # galaxy_test_base-26.0.3.dev0-py3-none-any.whl
$ uv pip install --no-deps --reinstall galaxy_test_base-26.0.3.dev0-py3-none-any.whl
$ python -c "import galaxy_test.base.api; print('ok')"
ok
```

`galaxy-app` was never installed. Calling the `celery_parameters` fixture body in that environment still raises `ModuleNotFoundError: No module named 'galaxy.celery'`, which is the intended behavior: only tests that start a celery worker need the app.

## Every module in the package, with the fix

All of `galaxy_test.base.*` imports except `populators`:

| Module | Result |
| --- | --- |
| `api`, `api_asserts`, `api_util`, `constants`, `decorators`, `env`, `interactor`, `json_schema_utils`, `mock_http_server`, `rules_test_data`, `testcase`, `uses_shed_api`, `workflow_fixtures` | imports |
| `populators` | `ImportError: cannot import name 'convert_and_import_workflow' from 'gxformat2'` |

## `populators` has three more reasons to fail

The commit message names `populators` and the selenium framework as casualties of the `galaxy.celery` import. That was true, but on `release_26.0` this commit alone doesn't make `populators` importable from a clean install. Each of these is independent of the celery import and of each other:

| Cause | Detail | Other branches |
| --- | --- | --- |
| `gxformat2` has no upper bound | `setup.cfg` asks for `gxformat2>=0.23.0`; pip picks 0.30.0. `populators` imports `convert_and_import_workflow`, which 0.25.0 removed. 0.23.0 and 0.24.0 work. | `release_25.1` has it too (unbounded `gxformat2`). `release_26.1` onward stopped using the name. |
| `rocrate` isn't declared | `populators.py:86` imports `rocrate.rocrate` at module level. | Every branch through `dev`. |
| `galaxy.schema` isn't declared | `populators.py:92,96` import `galaxy.schema.fetch_data` and `galaxy.schema.schema`; `galaxy-schema` isn't a dependency. | Every branch through `dev`. |

Found by pinning `gxformat2==0.23.0` and then installing `rocrate`; the next failure was `No module named 'galaxy.schema'`. I stopped there, so there may be more behind it.
