Run via Claude Opus 5.6 at high effort.

Two refactorings now come before the fix: the pair indicators are read in one place, and the rows are grouped before the request is built.

1. **Read the rule builder's pair indicators in one place.** One table in `RuleBuilder/pairedFiles.ts` lists the spellings and what they mean. Reading a cell and the error message both use it.
2. **Group the rule builder's rows before nesting them.** `groupRows` in the new `RuleBuilder/rowGroups.ts` finds the rows that go into the same innermost list or pair. `buildRequestElements` goes through these groups, instead of looking for the place of each row again. It is about half as long, and no longer keeps a second tree of identifiers to find repeated ones.

With the groups there, the fix is small. A sample is one group, so a lone forward file is a group with one file. The check of the samples uses the same groups.

Two small fixes sit between the refactorings and the main fix: a failed rule disables the button, and the list of problems stays visible.

The baseline tests, which pass with the old code, got two more cases: several collections with nested lists, and two files with the same place in a pair.
