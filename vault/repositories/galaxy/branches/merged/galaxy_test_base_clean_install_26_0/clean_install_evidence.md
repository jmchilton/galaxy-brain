# Clean-install evidence

Run 2026-12-28 while polishing, on head `9e38c06f418` against its base `release_26.0` `69b4e6e6df5`, which contains #25541. No patch was applied to either side.

## Method

Each side was exported with `git archive` (`packages`, `lib/galaxy`, `lib/galaxy_test`, `client/src/utils/navigation`, `LICENSE.txt`) so nothing from a checkout was on the path. For each row, a new `uv venv`, then `uv pip install <export>/packages/test_base` (plus `<export>/packages/test_selenium` for the selenium rows). uv took the sibling `galaxy-*` packages from the same export and everything else from PyPI. A script then imported every module directly below `galaxy_test.base` (14) and, for the selenium rows, `galaxy_test.selenium` (56, including the `jupyter` subpackage), from `/` with `python -I`. The two packages' own `__init__.py` files aren't counted.

## Results

| Install | Python | Side | gxformat2 | Modules that import |
|---|---|---|---|---|
| `galaxy-test-base` | 3.12 | `release_26.0` | 0.30.0 | 13 of 14 |
| `galaxy-test-base` | 3.12 | branch | 0.24.0 | 14 of 14 |
| `galaxy-test-base` + `galaxy-test-selenium` | 3.12 | `release_26.0` | 0.30.0 | 14 of 70 |
| `galaxy-test-base` + `galaxy-test-selenium` | 3.12 | branch | 0.24.0 | 70 of 70 |
| `galaxy-test-base`, `gxformat2==0.23.0` | 3.10 | branch | 0.23.0 | 14 of 14 |

Every failure on `release_26.0` is the same error, raised at `galaxy_test/base/populators.py:76`:

```
ImportError: cannot import name 'convert_and_import_workflow' from 'gxformat2'
```

The 56 selenium-row failures are `populators` and 55 of the 56 `galaxy_test.selenium` modules. `framework` imports the function itself and the rest import `framework`; only the `jupyter` subpackage imports.

## The undeclared imports behind the first failure

On `release_26.0`, `galaxy-test-base` on Python 3.12, fixing one thing at a time by hand:

| Added by hand | `import galaxy_test.base.populators` |
|---|---|
| `gxformat2<0.25` | `ModuleNotFoundError: No module named 'rocrate'` |
| and `rocrate<0.15.0` | `ModuleNotFoundError: No module named 'galaxy.schema'` |

The branch install resolved `rocrate` 0.14.2, `pydantic` 2.14.4, `referencing` 0.37.0, `typing-extensions` 4.16.0 and `jsonschema` 4.26.0.

## The published package

`uv pip install galaxy-test-base==26.0.2` into a new Python 3.12 environment resolved gxformat2 0.30.0, and `import galaxy_test.base.populators` raised the same `ImportError` at `populators.py:76`. It also resolved `galaxy-util`, `galaxy-tool-util` and `galaxy-tool-util-models` 26.1.2, since those requirements have no upper bound.
