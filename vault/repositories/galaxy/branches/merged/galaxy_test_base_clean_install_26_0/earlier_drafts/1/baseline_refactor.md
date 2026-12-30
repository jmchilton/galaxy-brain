Run via Fable 5.2 at high effort.

No refactoring of the base branch was performed.

## Why

The branch is one commit, `66994016600`, on `release_26.0` `b375db4677e`. It changes five lines of `install_requires` in two files and nothing else:

- `packages/test_base/setup.cfg`: adds `galaxy-schema` and `rocrate<0.15.0`, and limits `gxformat2` to `>=0.23.0,<0.25.0`.
- `packages/test_selenium/setup.cfg`: limits `gxformat2` to `>=0.23.0,<0.25.0`.

Every line changes what a clean install resolves, so each is part of the fix. Nothing is moved, renamed or restructured, and no line could land on the base without changing its behavior.

## A split I considered

The commit could be divided into "declare the missing `rocrate` and `galaxy-schema`" and "limit `gxformat2`". Both halves are fixes, so this is not a refactor baseline, and I left the history alone.

The split wouldn't help the merge forward either. `release_26.1` conflicts on the `gxformat2` line in both files whether it arrives in one commit or two, because the merge brings both.
