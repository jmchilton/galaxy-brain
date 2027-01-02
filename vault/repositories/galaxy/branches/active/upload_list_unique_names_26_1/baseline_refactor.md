No further refactoring of the base branch was performed. The two refactorings from the first round still come before the fixes, and the order of the commits is still good.

Run via Opus 5.6 at medium effort.

Read at `b46cc07505f`; the history was not changed.

| Commit | Kind |
| --- | --- |
| `42bc8dada55` Baseline tests | Tests |
| `2d55daa7ae4` Choose the same local file again | Bug fix, same lines as in 26.2 |
| `e183239cdf2` Name the pairs of a list in one place | Refactoring |
| `f0cd680a679` Build the items of an upload once | Refactoring |
| `f4c6d31cace` Leave pasted texts without content out | Bug fix |
| `dadf1b9c2f3` Keep the name of a pair if it comes up once | Small change of behaviour, now with a test |
| `dd49897c80d` Keep all files of a list | The fix |
| `b46cc07505f` Show the names of pairs | Added with the larger scope |

- **Reset of the file input:** nothing else depends on it but the browser test in the fix, so it only has to come before that. It can stay where it is.
- **Names of pairs in the preview:** last is right. It is a change users see, it builds on the refactoring of pair names, and it can be dropped alone if reviewers don't want it.
- **The longer-extension rule** is part of the fix, which is its only user.
- **Not worth a commit:** the fix also renames the style classes of the pairing preview so that both previews share them. That is a few lines, and only makes sense together with the second preview.
