Run via Claude Opus 5.6.

Findings 1 and 2 are done, 3 is not.

- **1 and 2:** the messages are made by `describeEmptyCells` in `emptyCells.ts`, with its own tests. It gives other advice if every row is empty, or if the collection has pairs. This also settles the open question of the [test challenge](test_challenges_debrief.md): a pair without an identifier gets the warning too.
- **3, left:** a rule can make a cell of only spaces, and the message then shows it in brackets. That's rare and harmless.

After the change the 29 unit tests for the form, the messages and the tool form pass, and each commit passes with its own tests.

<details><summary>Full review</summary>

# Thermo-nuclear review after the rescope

Reviewed `a8120bf2f91..7227d45cfb2`, the last commit closest. The five commits before it hold up: every check is written once, and the rules' errors are out of the rules. I have no structural objection to them.

The last commit has one real problem. The advice in the message depends on what kind of column is empty, and that is the wrong thing to depend on. It makes the code branchy, and it gives wrong advice for the case the branch was made for. One change fixes both.

Patch against `7227d45cfb2`: `/var/tmp/empty_list_identifier/thermo2/proposal.diff`. It covers 1 and 2.

## Insist on

### 1. The advice should depend on the rows, not on the kind of column

`client/src/components/RuleCollectionBuilder.vue:1168-1202`, `columnsToFill` and `emptyCellMessages`

`emptyCellMessages` compares `content`, a word meant for the message, with `"collection name"`, `"link"` and `"path"` to choose the advice. Changing the wording of a message would change what the code does. The two special cases are also too narrow:

- **Pairs.** The warning about incomplete pairs is only given for an empty link. But filtering out half of a pair leaves an incomplete pair whichever cell was empty. With merged sample names, which is the bug of the issue, the second row of each pair has no identifier:

  | Link | Sample | Pair |
  |---|---|---|
  | l1 | s1 | 1 |
  | l2 | | 2 |

  The form says "Add the missing identifiers to your data **or filter out these rows**". Doing that imports `s1` with only `forward`. [The first review](../../subagents/rescope_review_1.md) ran the same result for links: Galaxy stores it without a message. An empty pair indicator or collection name has the same problem.
- **Empty columns.** Only an empty Collection Name column gets its own advice. If all identifiers or all links are empty, the form still suggests filtering out every row.

Both questions can be asked of any column: are all its rows empty, and does the import have pairs? Then no kind of column needs its own case:

```ts
if (emptyRows.length === rows.length) {
    return `${name} has no ${content}s. Add them to your data, or change or remove the definition that uses this column.`;
}
const problem = `${name} has no ${content} in ${nameRows(emptyRows, describeRow)}. Add the missing ${content}s to your data`;
return hasPairs
    ? `${problem}. Filtering out these rows can leave incomplete pairs.`
    : `${problem} or filter out these rows.`;
```

**What changes for people:**

- The warning about pairs shows for every kind of empty cell. It says "can", because nothing is left incomplete if both halves are filtered out.
- A column without any value is reported as a whole, without naming rows. This includes a table with one row.
- For collection names, the message no longer says to enter a name. Once the definition is removed, the name field appears, and if it's empty the form says "Name the collection."

### 2. Move the messages to `emptyCells.ts`

Same place, and `client/src/components/RuleBuilder/emptyCells.ts`

What decides the message is rows, columns and a few facts, nothing of Vue. Now half of it is in the module and half in a component of 2163 lines, and every wording needs a mounted form to test it.

- `describeEmptyCells(rows, requiredColumns, { colHeaders, hasPairs, describeRow })` goes to `emptyCells.ts`. `rowsWithEmptyCell` and `nameRows` are then private, so the module exports two functions instead of three.
- **These stay in the component:** `columnsToFill`, because it reads the definitions and the kind of import, and `describeRow`, because it reads the definitions and the sources. Moving them would only mean passing the form's fields along. I'd call the first `requiredColumns`, since nothing fills them.
- `hasPairs` is `this.collectionType.includes("paired")`. The form works that out already.
- `mapping.type == "ftp_path"` replaces comparing two mapping objects.

The component goes from 2163 lines to 2148, two more than the base. Three of the component's tests for wordings become tests of the function, in a new `emptyCells.test.ts` with six tests. The patch also changes two expectations in the component's tests.

**Merging (ran, for 1 and 2 together):** no new conflicts. 26.0 and `dev` keep the one each that they have now. 26.1 and 26.2 have none. `fetch_import_failures_26_2` has only its two Python files. The conflict with `dev` is in the same import lines, and the import has one name less.

## Optional

### 3. `describeRow` can miss a name it has

`RuleCollectionBuilder.vue:1644`

It takes the first value that isn't `""`, but `nameRows` also treats spaces as empty. If a rule produces a link of only spaces, the row gets no description, although its identifiers are known. This is rare, as spaces in the pasted data are already removed. Exporting `isEmpty` and using it in `describeRow` would leave one meaning of "empty". I read this and didn't run it.

**Merging:** not tried. It's in the lines this branch adds.

## Considered, not recommended

- **A table from definition type to word** (`url: "link"`, and so on). Two of the three groups have a condition: collection names need an identifier, and links aren't checked for existing datasets. The table would need those too. The few lines of `requiredColumns` are easier to read.
- **Checking only the first link column**, to avoid the repeated message. An identifier and a pair indicator can also share a column, so removing repeats is needed anyway.
- **Moving the other checks out too.** Same answer as in [the first round](../1/thermo_nuclear_review.md): they are one line each and read the form's fields, and it would conflict with `readyToCreate` in `fetch_import_failures_26_2`.
- **The immediate watcher** (6 of the first round) is still open and still not worth it.

## How it was checked

All in a copy of the files in `/var/tmp/empty_list_identifier/thermo2`.

- **The new `emptyCells.test.ts`:** 6 of 6 pass. This ran in Node with a small stand-in for Jest's functions (`shim.mjs`), not in Jest.
- **Messages before and after, in ten cases:** the form's own functions, cut out of the `.vue` file and called on a plain object (`form.mjs`, output in `form.txt`). This shows the wrong advice of 1 at `7227d45cfb2`.
- **Trial merges** with `git merge-tree`, and Prettier with the repository's settings: clean.
- **Not run:** Jest, so neither the changed component tests nor the new file in Jest itself. Also ESLint, `vue-tsc`, a browser and the E2E test. By reading, the E2E test still passes: its message has one empty row of three and no pairs.
- **Not run:** the import of a pair after filtering out a row without an identifier. I read that code; the rows that are left are the same as in the run for links.

## Verdict

Not yet, because of 1: the form advises people with merged cells in paired data to do something that loses half of each pair. With the patch I'd approve it. Run Jest on the two test files first.

</details>
