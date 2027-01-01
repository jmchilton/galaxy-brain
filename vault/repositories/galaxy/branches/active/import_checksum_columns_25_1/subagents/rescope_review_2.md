# Review of the second expansion

Two of three findings led to changes, each in a commit of its own on top of the branch.

Fixed:

- **A number in a second `Tag` cell stopped the import of a sample sheet.** Excel cells can arrive as numbers, and the grid treated them as text. `release_25.1` ignored the second column, so this branch caused it. The first `Tag` column had the same problem before and is fixed too. Reproduced in a client test.
- **Guessing the delimiter could look at one very long line.** The commit from 26.2 reads up to 65,536 characters of it, and guessing takes longer the more text there is. Now it is 8,192. The same change for 26.2 has its own branch.

Not acted on:

- **The message of the short-rows commit** still says "Now that rows below a blank line are read", which isn't so on 25.1. Its backport note corrects that.

<details><summary>Full review</summary>

Reviewed at `8aa31ac96fb`, against `f385d77d472`.

- **Delimiter** (run): 35,000 random sheets with Windows line ends, quotes, line breaks in cells, blank cells and short rows, read by the parsers of `release_25.1` and of the branch. Every sheet that 25.1 read correctly is read the same. 2,781 that it refused and 2,096 that it misread are now right.
- **Tags** (read): both files of a pair get all tags, and blank cells add none. A comma at the end still sends an empty tag, as in 25.1. Nothing else in the grid sets tags.
- **History** (run): the baseline tests come first, the refusal was last, the delimiter commit is unchanged from 26.2, and the restored test of short rows differs from 26.2 only by its cases with a blank line.

The review ran no client tests. The fixes were tested afterwards.

</details>
