Run via Claude Opus 5.6.

# Thermo-nuclear review: what was acted on

Findings 1 to 5 are done, 6 is not. 2 needed one more change that the review missed: the tool form (`Form/utilities.js`) also reads the errors from the rules, to refuse an Apply Rules run with a broken regular expression. It now checks the rules themselves. Otherwise a broken rule would reach the server, and an error saved with an older rule would block the form for good.

Not acted on:

- **6, an immediate watcher.** It gains little and would conflict with `fetch_import_failures_26_2`, as the review says.

Trial merges after these changes: two small conflicts, each in import lines. `Form/utilities.js` with 26.0, and `RuleCollectionBuilder.vue` with `dev`. None with 26.1, 26.2 or `fetch_import_failures_26_2`.

<details><summary>Full review</summary>

## Review of `a8120bf2f91...d11dd8f8863`

The behavior is right, and the new check is in the right place: after the rules, in the client. But it adds to two weak spots in the form instead of removing them: every check is written down twice, and the rules' errors are stored in the rules. I'd fix 1 and 2 before the PR. 3 and 4 are cheap. 5 and 6 are optional.

**How it was checked.** I made the changes of 1, 2, 3 and 6 in a copy of `client/` in `/var/tmp/empty_list_identifier/thermo/wt`, with one branch each (`p1`, `p2`, `p3`, `p4`), and `all` for 1 to 3 together. The worktree wasn't touched. 1 to 3 as a patch: `/var/tmp/empty_list_identifier/thermo/findings_1_to_3.diff`. The suggested code in 4 and 5 wasn't run.

- **Jest with 1 to 3:** the branch's file, `RuleDefinitions.test.ts` and the tests in `RuleBuilder/`, with the stricter assertion of finding 4: 68 pass, 1 fails. That one expects the old behavior that finding 1 changes.
- **Merging:** `git merge-file` for each changed file into 26.0, 26.1, 26.2, `dev` and `fetch_import_failures_26_2`. The branch as it is conflicts only with `dev`, in the import lines. 1, 2 and 3 add no conflict anywhere.
- Not run: ESLint, `vue-tsc`, a browser, the E2E test, and any test on a merged result.

## Insist on

### 1. Every check is written down twice, and the new one needs guards because of it

`client/src/components/RuleCollectionBuilder.vue:1181-1235` and `:1549`

`validInput` lists all checks, and `validityErrorMessages` lists them again with their texts. The new check had to go into both, so it got a data structure in between, `columnsWithEmptyIdentifiers`. That has two guards for cases that belong to other checks: a failed rule, and a mapped column that doesn't exist. The second guard silently skips the column and leaves **Create** enabled, so that a third place, in `createCollection`, can refuse it after the click.

The form can be created exactly when there is no message. Say that, and make the missing column a normal check:

```js
mappedColumnsExist() {
    const mappedColumns = this.mapping.flatMap(({ columns }) => columns);
    return !mappedColumns.some((column) => column >= this.colHeaders.length);
},
emptyIdentifierMessages() {
    return this.identifierColumns()
        .map((column) => ({ column, rows: rowsWithEmptyCell(this.hotData.data, column) }))
        .filter(({ rows }) => rows.length > 0)
        .map(({ column, rows }) => `Column ${this.colHeaders[column]} has no identifier in ...`);
},
validInput() {
    return this.validityErrorMessages.length == 0;
},
validityErrorMessages() {
    ...
    if (!this.validRules) {
        messages.push("There is an error with one of your rules.");
    } else if (!this.mappedColumnsExist) {
        messages.push("You have undefined columns in your rules.");
    } else if (this.elementsType != "collection_contents") {
        // Apply Rules has always accepted empty identifiers, and its table is only a preview.
        messages.push(...this.emptyIdentifierMessages);
    }
```

Delete `columnsWithEmptyIdentifiers` and the block in `createCollection`. Keep `emptyIdentifierMessages` a computed property of its own, so that typing a name doesn't check all rows again.

**What changes for people:** "You have undefined columns in your rules." shows at once in the list, with the button disabled, instead of on an error page after the click. This also applies to Apply Rules, which refused the same rules after the click. The test "explains on Create that a mapped column doesn't exist" must change; it is in the baseline commit.

**Merging:** no new conflicts. `fetch_import_failures_26_2` adds `readyToCreate` just above `validInput` and uses it; the two fit together.

### 2. `applyRules` writes its errors into the rules, and the branch adds a flag beside them

`client/src/components/RuleBuilder/rule-definitions.js:858-886`, `RuleCollectionBuilder.vue:1149`

This is the cause of the bug in the second commit. `hotData` is a computed property that changes the rules it reads: `applyRules` sets `rule.error` and `rule.warn`. Vue 2 doesn't notice the new properties. The branch returns `hasRuleError` too, so a failure is now stored in two places, and the form reads one while the list of rules reads the other.

The errors also get saved. With a strict assertion, Apply Rules on this branch saves `error: null, warn: null` into the tool's parameters. 26.0 and later work around this by stripping such keys (`UI_ONLY_RULE_KEYS`).

Return the errors beside the headers, which are already per rule, and leave the rules alone:

```js
const applyRules = function (data, sources, columns, rules) {
    const colHeadersPerRule = [];
    // What to show with each rule. The rules themselves are saved, so they don't get it.
    const ruleStatuses = [];
    for (const rule of rules) {
        colHeadersPerRule.push(colHeadersFor(data, columns));
        if (ruleStatuses.some(({ error }) => error)) {
            ruleStatuses.push({ warn: _l("Skipped due to previous errors.") });
            continue;
        }
        const res = RULES[rule.type].apply(rule, data, sources, columns);
        ruleStatuses.push({ error: res.error, warn: res.warn });
        if (!res.error) {
            data = res.data || data;
            sources = res.sources || sources;
            columns = res.columns || columns;
        }
    }
    return { data, sources, columns, colHeadersPerRule, ruleStatuses };
};
```

- `validRules` is `this.hotData.ruleStatuses.every(({ error }) => !error)`.
- `RuleDisplay` and `RuleDisplayPreview` get a `status` prop and show that. `RulesDisplay` can return the result of `applyRules` as it is.
- `headersPerRule`, a parameter nobody passes, goes away.
- `for...of` needs a list. `RulesDisplay` must still pass one if the parameter has no `rules`.
- **Still needed:** replacing the edited rule in `handleRuleSave`. Vue 2 also misses `allow_unmatched` when it is added.

**Merging:** no new conflicts in the five files. `applyRules` is the same text in 25.1 to `dev`. From 26.0 on, stripping `error` and `warn` is then only needed for rules saved earlier.

## Worth doing

### 3. The order URL, deferred URL, FTP path is written out once more

`RuleCollectionBuilder.vue:1152-1180`, `:1647`

`describeRow` picks the link column with `url || url_deferred || ftp_path`. `validOnlyOnePath` and `validSourceColumn` each go through the same three, and `_datasetFor` picks in the same order. One property covers the first three:

```js
linkMappings() {
    const { url, url_deferred, ftp_path } = this.mappingAsDict;
    return [url, url_deferred, ftp_path].filter(Boolean);
},
validOnlyOnePath() {
    return this.linkMappings.length <= 1;
},
validSourceColumn() {
    const requiresLink = ["ftp", "raw", "remote_files"].includes(this.elementsType);
    return !requiresLink || this.linkMappings.length > 0;
},
```

`describeRow` then starts with `const [linkMapping] = this.linkMappings;`. Leave `_datasetFor`: it does something different for each type.

**Merging:** no new conflicts.

### 4. The Apply Rules test compares the rules with themselves

`client/src/components/RuleCollectionBuilderIdentifiers.test.js:199-220`

`initialRules` is passed in and then expected back. The form copies the list but not the rules in it, so both sides are the same objects. The test passes whatever the form writes into them, including the `error` and `warn` of finding 2. Write the expected rules out and drop `objectContaining`:

```js
expect(saveRulesFn).toHaveBeenCalledWith({
    rules: [{ type: "add_column_group_tag_value", value: "condition", default_value: "" }],
    mapping: [{ type: "list_identifiers", columns: [0] }],
});
```

Ran: this fails at HEAD and passes with finding 2.

**Merging:** the file is new. It needs the port to Vitest anyway.

## Optional

### 5. `completeRows` does more than its name says

`client/src/components/RuleBuilder/emptyCells.ts:11`, `:17`

It makes the rows equally long and also empties cells that have only spaces. The second is a decision about people's data, and the name hides it at the call in `hotData`. I'd call it `normalizeRows` and name both in its comment.

All rows are equally long after it, and with finding 1 the column exists. So `rowsWithEmptyCell` doesn't need `rows[index]?.[column]`:

```ts
return rows.flatMap((row, index) => (isEmpty(row[column]) ? [index] : []));
```

**Merging:** a new file, and one line in `hotData`.

### 6. The first `validInput` event can come from the watcher

`RuleCollectionBuilder.vue:1291`, `:1339-1341`

The old comment in `created` asks whether `immediate` would do. It would: with `immediate: true` on the `validInput` watcher, the extra `$emit` and the comment go away. The Jest tests pass with it.

**Merging:** one new conflict with `fetch_import_failures_26_2`, which renames this watcher to `readyToCreate`. Solve it by making `readyToCreate` the immediate one. This gains little, so I'd leave it until that branch is merged.

## Considered, not recommended

- **Moving all checks out of the component.** It has 2146 lines at the base, 2163 on the branch and 2133 with 1 to 3. The checks read many of the form's fields, so a module would need them all passed in, and it would conflict with `readyToCreate`. Removing the repetition gains more.
- **Changing the emptiness filter to trim.** It must stay the same as `rules_dsl.py`.
- **Selectors, the Selenium helper and the E2E test:** read in the diff only. No structural objection.

## Verdict

Not yet, because of 1 and 2. With those two I'd approve it.

</details>
