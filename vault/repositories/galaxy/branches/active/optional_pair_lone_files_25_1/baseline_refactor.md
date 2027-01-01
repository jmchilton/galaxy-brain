Run via Claude Opus 5.6 at high effort.

Three refactorings now come before the changes in behavior. The third is new: the button follows the list of problems.

1. **Read the rule builder's pair indicators in one place.** Not changed in this round.
2. **Group the rule builder's rows before nesting them.** The type of pair (`pairType`) is now worked out here. Before, a later commit replaced the first version of it.
3. **Derive the rule builder's button from its list of problems.** The button had its own list of the same five checks. Now it is enabled when there are no messages, so a new check only has to be added once. The check for columns that don't exist gets the name `mappedColumnsExist`. Both were part of the main fix before.

The main fix also starts `identifierProblems.ts`, so the next commit only adds checks to it and no longer moves code between files.

The change to Apply Rules on the server stays one commit. It is small, and passing on the type of the collection is the fix itself.

The baseline tests didn't change.
