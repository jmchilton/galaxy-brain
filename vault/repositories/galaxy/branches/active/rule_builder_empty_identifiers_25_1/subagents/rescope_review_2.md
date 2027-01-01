Run via Claude Opus 5.6.

# Review after the second rescope

**What was done**

- **1, columns still counted after they were removed:** fixed. For "Split Column(s)" the columns of the first half are kept, not the longer half, so that it works the same with and without rows.
- **2, order of the commits:** short rows are now filled up in a commit of their own, before the check that needs it. The other point is left: "Keep the errors of rules out of the rules" alone still has a frozen form if a needed rule is removed, and the commit after the next one repairs it.
- **Optional points:** left. `null` as a column can only be typed in by hand, and missing metadata is the same on the base.
- **"URL" for remote files always fails:** needs its own issue.

<details><summary>Full review</summary>

Reviewed `a8120bf2f91...e57315180c4`, mainly `6b8d423e4f6` and everything that changed since `7227d45cfb2`.

**The new check is sound, and nothing has to be fixed before the PR.** It gave no false error for any rule list with valid values that the server accepts and that leaves rows. The gaps are in the other direction: after some rules, a column that is gone isn't noticed if the table is empty (1). Commits 3 to 5 also each have a small fault that a later commit repairs (2).

**How it was checked.** "Ran" means plain Node and Python on exported copies of the code, in `/var/tmp/empty_list_identifier/rr2`. Everything else was only read.

- `fuzz.py`, `cmp.cjs`: 60,000 random rule lists on a `list:paired` collection of four datasets, run by the server's `rules_dsl.py`, the base and HEAD, and by HEAD without data as in the previews. All 18 kinds of rules except the numeric filter.
- `pts.cjs`: single cases, on the base and on commits 3 to 7.
- `form.cjs`: the form's real code and template in Vue 2 with jsdom, with stand-ins for the grid and the rule editors.
- `spec.cjs`: the 49 cases with data of `rules_dsl_spec.yml`.

No Jest, browser, E2E test, build, ESLint or `vue-tsc`.

## Problems

### 1. Low: after "Remove Column(s)", a table without rows still counts the removed columns

`client/src/components/RuleBuilder/rule-definitions.js:21-29` (`removeColumns`), used at 490 and 824, and now by the check at 858-863

`removeColumns` looks for the text `"0"` in a list of numbers, so it never removes anything. With rows this doesn't matter, because the columns are counted from the first row. Without rows, `columns` is too long.

- **Ran:** Apply Rules without a collection, as in the workflow editor. The rules are: identifier as column A, remove column A, filter on column A. There is no error, the button is enabled and the rules are saved. The same rules with a collection give "This rule uses a column that doesn't exist.", and the server fails on them.
- **Ran:** in the random lists without "Split Column(s)", this is most of what the preview missed (232 lists, 58 after the fix below).
- **Ran:** the reverse is possible only with hand-written JSON. `"target_columns": ["0"]` removes nothing from the rows, but shortens `columns`, so the preview refuses a rule that is fine.

The bug is older than the branch, and the base has the same gap. It matters now because the new check relies on `columns`, and the debrief says that the tool form refuses such rules.

**Fix:** compare numbers, `targetColumns.indexOf(parseInt(index, 10))`. **That line alone isn't enough:** `split_columns` removes only `targets0`, so if the halves differ in size, `columns` can get too short. Ran: this gave 2 false errors. Keeping the longer of the two halves gave none. If this doesn't go into the branch, correct the debrief's sentence and leave it for a separate fix.

### 2. Low: three commits have faults that the next ones repair

HEAD is fine. This matters only if someone bisects, or if the PR is split.

- **`4cc63198180` alone (ran):** remove the rule that made a column a filter uses, then edit the filter to an existing column. The form stays frozen in the old state. On the base it recovers, and from `6b8d423e4f6` on there is no freeze.
- **`6b8d423e4f6` and `5eece986f9c` (ran):** if the first pasted row is shorter than the others, a filter on a column that only the others have is now refused. On the base it works and the import is sent. `0b6222cdd94` repairs it by filling up short rows.

**Fix:** put `normalizeRows` with its use in `hotData` before `6b8d423e4f6`, for example as its own commit. Squash `6b8d423e4f6` into `4cc63198180`, or accept the first point. The position before `5eece986f9c` is right, since that commit removes the accidental stop.

## Optional

- **Column values that are `null` or `NaN`** (`rule-definitions.js:861`). Ran: `"target_column_1": null` typed in the source view still sends `s1undefined`. I found no way to get this from the menus, and the server refuses it in Apply Rules. `column !== undefined && !(column < columnCount)` would catch both. A key that is missing altogether would still pass.
- **Metadata that isn't there.** Ran: "identifier1" on a flat list followed by Basename still gives the text `undefined`, as on the base. The server fails on it.

## Your questions

- **False errors, with rows (ran):** none. HEAD accepted all 22,435 lists that the server accepted and that left rows, with the same data.
- **False errors, without rows (ran):** the previews showed none for those lists. If a filter has dropped every row, HEAD refuses a later rule on a missing column (561 lists). The server accepts those because it has nothing to look at. Refusing is right, as the same rules fail on a collection with rows.
- **Starting from no columns:** right for Apply Rules. The server also starts from rows without cells (read), and the 11 example rule lists of the API tests pass the preview without an error (ran).
- **String or missing values (ran):** `"0"` works as before. A missing key isn't reported by the check; if the rule then throws, it gets the general error. `null` counts as missing only if there are no columns at all.
- **`columns` without data:** never too short with valid values. Too long after `remove_columns`, `split_columns`, and a regular expression with both a replacement and a group count, which the form doesn't save.
- **Halves of different size after a split (ran):** the first row can be shorter than the next. A filter on the extra column worked on the base and is refused now. The form never offered that column and the server fails on it, so I'd leave it.
- **Rules in use while being edited (ran and read):** none. The editor keeps its values to itself until they are saved, and the saved rule replaces the old one. Column definitions are edited in place, but they aren't rules.

## Checked, no problem found

- **Removing a needed rule, then correcting the other (ran):** error and disabled button, then both clear.
- **Unknown rule type typed in the source view (ran):** the button is disabled, where the base froze with it enabled. The list of rules stays empty, because its title can't be made, so only the general message shows.
- **Shared specification (ran):** all 49 cases give the expected data, without an error on any rule.
- **`remove_columns` and `split_columns`** aren't checked for missing columns. That's right, the server accepts them.
- **The general `catch`:** it logs the error, and the cases it catches froze the form on the base.
- **New messages in `emptyCells.ts` (read):** they cover the three findings of the last review. If no row has a collection name, the message no longer says to enter one in the form, but "Name the collection." appears once the definition is removed. The text that the E2E test expects still fits.
- **Tests (read):** the checks that moved from the form's tests to `emptyCells.test.ts` are still made, and nothing was weakened to pass.

## Seen on the way, not part of this branch

For remote files, the metadata menu offers "URL" and "URL (deferred)" (`RuleCollectionBuilder.vue:1101`), but the rule knows only `uri`. Ran for "URL": it always fails with "Unknown metadata type [url]", on the base too. It needs its own issue.

</details>
