Run via Fable 5.2 at high effort.

No refactoring of the base branch was performed.

## Why

The branch is one commit, `72d6fe79828`, on `release_26.0` `b375db4677e`. It changes `install_requires` in two files and nothing else: 6 lines added and 1 changed in `packages/test_base/setup.cfg`, 2 added and 1 changed in `packages/test_selenium/setup.cfg`. Nothing is moved, renamed or restructured, so there is no refactoring to lift out.

## A split I considered

The re-scope makes one split look possible, so I checked it. The ten lines fall into two groups:

- **Four lines change what a clean install does.** The `gxformat2` limit in both files, and `rocrate<0.15.0` and `galaxy-schema` in `packages/test_base`. These are the original scope, kept as `galaxy_test_base_clean_install_26_0_alt_original_scope` (`66994016600`).
- **Six lines declare packages that another dependency installs today.** `galaxy-tool-util-models>=26.0`, `pydantic>=2.7.4`, `referencing` and `typing-extensions` in `packages/test_base`, and `galaxy-schema` and `seletools` in `packages/test_selenium`.

The second group could go first as a "no install result changes" commit, with the fix on top. I left the history alone, for four reasons.

- **It isn't a refactor.** John's decision is that an undeclared direct import is a bug. By that rule `rocrate` and `galaxy-tool-util-models` are the same fix. They differ only in whether some other package happens to install them, which is an accident of the dependency graph and not a property of the change.
- **The first commit wouldn't be provably behavior-preserving.** `referencing` arrives only when the resolver picks `jsonschema` 4.18 or later, and the `jsonschema` requirement has no floor. In an environment that holds `jsonschema` lower, the new line changes what is installed. That is the point of declaring it.
- **Merge forward gets no easier.** Each file conflicts on `release_26.1` only on its `gxformat2` line, which belongs to the fix, and the six declaration-only lines merge cleanly. Both files are deleted on `release_26.2` whether the lines arrive in one commit or two.
- **The comparison already exists.** `git diff galaxy_test_base_clean_install_26_0_alt_original_scope..galaxy_test_base_clean_install_26_0` shows exactly the six declaration-only lines, for anyone who wants to read the two groups apart.

## The head moved while I worked

I started on `dc92076e95a`, the head I was given. Another session amended the commit during my run, and the branch is now `72d6fe79828`. The amendment adds `>=26.0` to `galaxy-tool-util-models`, moves the new lines away from the ends of the two lists, and rewrites the commit message's merge-forward paragraph. It is still one commit that changes only `install_requires`, so I rechecked the points above against it and the answer is the same. I made no change to the worktree.
