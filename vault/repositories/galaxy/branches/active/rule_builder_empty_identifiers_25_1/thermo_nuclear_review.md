Run via Claude Opus 5.6.

The one finding is done. `removeColumns` now really removes columns. "Split Column(s)" keeps the columns of the first half, as the first row decides what columns there are. The JavaScript test of the shared rule cases compares the list with the first row, and has one more case for halves of different size.

<details><summary>Full review</summary>

<details><summary>Full review</summary>

# Thermo-nuclear review after the second rescope

Reviewed `a8120bf2f91..e57315180c4`, mainly what is new: `applyRule` in `rule-definitions.js`, and `describeEmptyCells` as merged.

**Approved.** I have no structural objection. One small fix is worth making first: the new check relies on a column count that an old helper gets wrong.

## Worth doing

### 1. Removed columns are still counted when there are no rows

`client/src/components/RuleBuilder/rule-definitions.js:21`, `removeColumns`, used by `applyRule` at `:858`

`applyRule` asks `colHeadersFor` how many columns there are. With rows, that counts the cells of the first row. Without rows, it counts the `columns` list, and `removeColumns` never removes anything from that list: `for...in` gives the index as text (`"1"`), and the rule has numbers (`1`).

This mistake is older than the branch and did little harm, because the list was mostly used for column letters. Now it decides whether a rule fails. **The tool form of Apply Rules always checks without rows**, so it misses this case:

1. Add the identifier (A) and the row number (B).
2. Remove column B.
3. Filter on emptiness of B.

| Ran | Now | With the fix |
| --- | --- | --- |
| The rules with a row, as in the editor | Error beside the filter | The same |
| The rules without rows, as in the tool form | **No error** | Error |
| The same rules on the server, with a row | `IndexError` | – |

A column that is gone after **Split Column(s)** is missed in the same way. The fix is one line instead of seven:

```js
const removeColumns = function (columns, targetColumns) {
    return columns.filter((_column, index) => !targetColumns.includes(index));
};
```

**A test for it:** `RuleDefinitions.test.ts` already runs every case of the shared specification. For cases that end with rows, it can also compare the number of columns with the width of the first row:

```ts
if (result.data.length > 0) {
    expect(result.columns).toHaveLength(result.data[0].length);
}
```

I ran that comparison outside Jest. Now it fails for cases with `remove_columns` and `split_columns`. With the fix it holds for all 48 cases that have data and expect no error. None of them gets a false error when run without rows.

**Merging (ran):** no new conflicts. 26.0 and `dev` keep the one each in import lines, 26.1 and 26.2 have none, and `fetch_import_failures_26_2` has only its two Python files. `removeColumns` is the same text in all of them.

Patch: `/var/tmp/empty_list_identifier/thermo3/proposal.diff`. It fits best in or before `6b8d423e4f6`.

## Considered, not recommended

- **Each kind of rule names its own columns,** instead of the three names in `applyRule`. All rules use the same three names for a single column, so the list is complete and much shorter than an entry in every rule.
- **Checking `target_columns` of Remove and Split too.** The scope evaluation settled this: the server accepts missing columns there.
- **Leaving out the general `catch`.** It is at the one place where all rules are applied, it logs the error, and without it one bad rule freezes the form. Checking the metadata of each row in each rule instead would be a lot more code.
- **One function for "this column exists"**, shared with `mappedColumnsExist`. It would only wrap a `>=`.
- **Passing the headers to `applyRule`,** since `applyRules` has just made them. It saves a cheap call and adds a fifth parameter.
- **`describeEmptyCells`:** nothing to change. The advice depends only on the rows and on whether there are pairs, and the form passes in what only it knows.
- **Size:** `RuleCollectionBuilder.vue` has 2148 lines, two more than the base. The new logic is in the modules.

## How it was checked

In `/var/tmp/empty_list_identifier/thermo3`:

- **Before and after the fix:** `run.cjs`, output in `run.txt`. It runs the real `rule-definitions.js` in Node, without Jest.
- **On the server:** `srv.py` runs the worktree's `rules_dsl.py`.
- **Trial merges** with `git merge-tree`, and Prettier on the changed file.
- **Not run:** Jest, ESLint, `vue-tsc`, a browser. That the tool form checks without rows is read in `Form/utilities.js`.

## Verdict

Approved. I'd take 1 along, because it's one line and the new check is incomplete in the tool form without it.

</details>

</details>
