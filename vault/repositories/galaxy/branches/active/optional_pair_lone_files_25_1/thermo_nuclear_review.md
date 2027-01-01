Run via Claude Opus 5.6 at high effort.

The checks of the identifiers now have a file of their own, `RuleBuilder/identifierProblems.ts`. What the form does, its messages, the server code and the tests didn't change. [The first round](earlier_drafts/1/thermo_nuclear_review.md) covers the older commits.

## Not acted on

- **Three checks for an error state in `createCollection` are no longer needed.** Nothing sets that state between the click and the request any more. I removed them and put them back: without them, the branch no longer merges cleanly into 26.0 and 26.1, where the same lines have changed. They can go on `dev`.
- **`RuleCollectionBuilder.vue` still has over 2,000 lines,** for the same reason as in the first round.

<details><summary>Full review</summary>

Reviewed `2f58cbad4b3` against `release_25.1`.

### 1. The checks were spread over two files (changed)

The first round left `rowGroups.ts` with only the grouping of rows, and `pairedFiles.ts` with only what a pair indicator means. The new commit put messages into both, and each file took something from the other's job. The form then chose between two checks.

Now these two files are as they were, and `identifierProblems.ts` has all the messages. The form calls one function.

### 2. The same steps for each message (changed)

Five times, the code checked whether any samples have a problem, listed them, and added a message. One small function does this now.

### 3. The type of pair was worked out in several ways (changed)

The form has one `pairType`, which the check and the request both use. It is there from the refactoring commit on, and it only ever is `paired`, `paired_or_unpaired` or nothing. Before, it could also be an empty text.

### 4. Apply Rules on the server (fine)

The function now gets the type of the collection it looks at, so a single collection needs no special case. It is also shorter than before.

### Checks

- **Old against new:** 20,000 random tables gave the same messages and the same pairs, 11,334 of them with a problem.
- **Tests:** the component tests pass at each commit, 17 at the end. The two Selenium tests of the branch and the type check pass. The API tests didn't run again, as the server code is the same.
- **Merging:** 26.0 and 26.1 merge cleanly. `dev` and `rule_builder_empty_identifiers_25_1` conflict in the same places as before this round.

</details>
