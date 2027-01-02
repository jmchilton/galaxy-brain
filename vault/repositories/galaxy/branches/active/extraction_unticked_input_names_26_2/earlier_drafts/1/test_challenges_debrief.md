Run via Claude Opus 5.6.

# Test challenges

Three of the five Vitest tests are gone, because the browser test checks the same things on a real history. Two stay, both made clearer. The browser test is unchanged. Commit `a9f40c57a29`.

## Dropped (Vitest)

| Test | Where the browser test checks it |
| --- | --- |
| Gives a deleted input's name to the checked input below it | First check after the form opens |
| Numbers a deleted input that is checked too, and not the other | After the deleted input is checked |
| Lets an input be renamed to the name of an unchecked one | Rename to `Reads`, then back to `Table` |

The second was the test in the "Baseline tests" commit, so that commit's test no longer exists at the end of the branch. The first two were the only users of the deleted-input fixture, which is gone too.

The cost: only the browser test now notices if one of these three breaks.

## Kept (Vitest)

- **Drops the number of an input that is checked again once its own name is free.** The only test of `ownName`. The other input is now renamed to `reads.txt`, not to `myfile.txt (2)`, which needed a comment to follow. It is a rare case, not worth more steps in the browser test.
- **Gives the name of an input the notebook doesn't use to the one it uses.** The only test that the boxes are set before the names when the form opens from a notebook. The two inputs are now two datasets; before, both had the id `ds-2`. No existing test could take it over without hiding what it checks.
- `renameInputVia` stays: an existing test and a kept one use it.

## Browser test: the right size

- It is one story on one history: open, check both, rename, create. Splitting it would repeat the slow setup.
- The rename part needs a helper and three `navigation.yml` entries, but it is half of the reported problem, and no other browser test renames an input in this form.
- It uses the existing helpers to set up, submit and check the workflow. The new helpers are each used more than once.

No API test is needed: the server didn't change.

## Checks

- The Vitest file passes: 50 tests.
- With the form from before the fix, both kept tests fail, each at its own assertion. Naming from `newName` instead of `ownName` fails the first one only.
- By reading, the browser test fails without the fix at its check of the second `Table`. It wasn't run again, because neither it nor the form changed.
- prettier and eslint have nothing to report. No Python changed.
