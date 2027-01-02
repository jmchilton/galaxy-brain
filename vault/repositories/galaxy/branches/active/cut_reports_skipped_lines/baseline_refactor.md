The loop of the Cut script was simplified in a commit of its own before the change. Nothing else should move.

Run via Opus at high effort.

## What was refactored

`b740e89a23e` (Simplify the loop of the Cut script) comes after the baseline test and before every change of behaviour:

- The loop over the columns is now one `map`, with its arrays declared where they are used.
- A commented-out older loop and an unused variable are gone.

The output is the same. The [code review](thermo_nuclear_review.md) compared the old and new script. This step only read the code and the history, and changed neither.

## What was considered and left

- **Skipping a line with `next`.** The setting's commit turns the `if`/`else` of the loop into an early `next`. Doing that in the refactoring would make the later diffs about ten lines shorter. It isn't worth rewriting four small commits that are already reviewed.
- **The docstring of `version_updates.py`.** The old text was already untrue for Select (`Grep1`), so the correction could stand alone. It is one line, and the new entry for Cut is the reason for it.
- **`chomp` instead of `chop`.** This is a bug fix and changes output, so it isn't part of the refactoring. It has its own commit.
