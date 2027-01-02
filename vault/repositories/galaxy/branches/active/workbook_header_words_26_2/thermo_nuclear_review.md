# Code quality review

Run via Claude Opus 5.6 at low effort.

Nothing blocks the branch, and the review changed no application code. The two newest commits are small and in the right places. One simplification is better made when `fetch_import_failures_26_2` is merged.

This is the third review. The [first](earlier_drafts/1/thermo_nuclear_review.md) covered the rule that matches headers, and the [second](earlier_drafts/2/thermo_nuclear_review.md) the alert and the errors for pairs. That code hasn't changed.

## Changed

Only tests, described in the [test challenges](test_challenges_debrief.md) and the [polish of the browser tests](polish_e2e_tests_debrief.md).

## Left

- **How the rule builder reports that it is ready.** It does this in two places: once when it is created, and then on each change. One watcher with `immediate: true` can do both. I tried it, and the tests pass. But it adds a conflict with `fetch_import_failures_26_2`, which changes the same watcher.
    - **When merging the two branches:** Git keeps the line in `created` without a conflict, but it then reports `validInput`, while the watcher reports the other branch's `readyToCreate`. Use one immediate watcher on `readyToCreate`, and remove the line in `created`.
- **A counter as the key of the rule builder.** It gives each workbook a new rule builder. The alternative is a rule builder that follows changes of its initial mapping, which would also have to decide what happens to rules the user has entered.
- **The prefixes `group:` and `name:` are in two places,** the sample sheet grid and the rule builder. The rule builder adds them in different code, which also handles several columns. Sharing two short strings wouldn't make either simpler.

## An older bug, not fixed

After a workbook was uploaded, going back and choosing **Paste data** has no effect: the rule builder still gets the rows of the workbook. `ruleBuilderModalEntryProps` in `BuildFileSetWizard.vue` prefers the workbook whenever there is one, whatever source is chosen. The alert with the ignored columns stays too, which I confirmed in a component test. That the rows stay is from reading the code.

The fix is probably small: use the workbook only if it is the chosen source. It isn't about headers, so it fits an issue of its own.

## Results

| Check | Result |
| --- | --- |
| Client tests in `Collections` and of the rule builder | 138 pass |
| Python tests of both parsers | 160 pass |
| Trial merges with `dev` and `fetch_import_failures_26_2` | one file with a conflict each, as before |

<details><summary>The full review</summary>

**Scope:** `git diff origin/release_26.2...HEAD`, seven commits up to `bbec37c3ae3`, mostly `8b9b2104dc5` (tags) and `bbec37c3ae3` (second workbook).

**Verdict:** approve. No file goes past 1000 lines because of the branch. `RuleCollectionBuilder.vue` has over 2100, and the branch makes it two lines shorter.

### 1. An immediate watcher written by hand (left, for the merge)

`RuleCollectionBuilder.vue`, `watch.validInput` and the end of `created`

Before the branch, `created` reported the state only if it was valid, so it wasn't the same as an immediate watcher. Now it always reports it, and the comment there asks if this is "comparable to watch immediate". It is. The immediate version is one line longer, but has one place that reports instead of two.

### 2. Three variables say that a workbook was read (left)

`BuildFileSetWizard.vue`: `workbookCompleted`, `parsedWorkbookUploadProps` and the new `workbookUploadCount`

`workbookCompleted` is true exactly when `parsedWorkbookUploadProps` is set, so it could go. All three are set together in `handleUploadedData`, so they can't disagree. `workbookCompleted` is older than the branch, and removing it gains one line on a release branch.

### 3. Tags in `attachExtraMetadata` (left)

`SampleSheetGrid.vue`

A table of three prefixes replaces what would be three branches. An entry for `tags` with an empty prefix means that there is no special case for plain tags. The table is typed by the column types, so a misspelled one is a type error.

The function is still a long chain of conditions, with four similar ones for checksums. `import_checksum_columns_25_1` replaces those with a table, so I didn't touch them.

### 4. Clearing the error of an upload (left)

`handleWorkbook` starts by clearing the message, as `SampleSheetWizard.vue` does. `useWorkbookDropHandling` owns the message and could clear it for both. This would save one line and change a shared file.

### 5. The rest of the branch

I read it once more and found nothing new. The open points of the second review still stand, with the same reasons.

</details>
