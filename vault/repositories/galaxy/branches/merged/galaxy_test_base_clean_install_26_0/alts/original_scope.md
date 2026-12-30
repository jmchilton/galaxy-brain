# Original scope

Branch `galaxy_test_base_clean_install_26_0_alt_original_scope`, head `66994016600`, on `jmchilton`.

It holds only the lines a clean install fails without: `gxformat2>=0.23.0,<0.25.0` in `packages/test_base` and `packages/test_selenium`, and `rocrate<0.15.0` and `galaxy-schema` in `packages/test_base`.

The working branch adds the packages the two import directly but got only through other dependencies: `galaxy-tool-util-models>=26.0`, `pydantic>=2.7.4`, `referencing` and `typing-extensions` in `packages/test_base`, and `galaxy-schema` and `seletools` in `packages/test_selenium`. A clean install resolves to the same packages on both branches.
