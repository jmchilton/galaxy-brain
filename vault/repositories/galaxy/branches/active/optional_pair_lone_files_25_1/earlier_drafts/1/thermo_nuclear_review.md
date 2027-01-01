Run via Claude Opus 5.6 at high effort.

The samples are now worked out once, for the check and for the request, and `validRules` no longer needs its `void this.hotData` line; the messages, the help text and the browser tests didn't change.

## Not acted on

- **Repeated and unknown indicators are still reported after the click.** With the groups, they could be listed before it, like the other problems. That changes what the form does for all kinds of lists, so it isn't part of this fix.
- **`RuleCollectionBuilder.vue` still has over 2,000 lines.** The branch makes it shorter. Splitting it up would make merging into `dev` and with the other open branch harder.
- **`validName`, `validSourceColumn` and similar checks** could be shorter. The other open branch already rewrites some of them.

<details><summary>Full review</summary>

Reviewed `e423db8cf89` against `release_25.1`. The behavior was right, but the structure needed work.

### 1. The samples were grouped twice (changed)

`matchOptionalPairs` grouped the rows by collection name and list identifiers. `buildRequestElements` then did the same again in another way, one row at a time. The two had to agree, and an earlier review had already found a case where they didn't. The result was also handed over as a set of row numbers, which the nested loop had to look up.

Now `groupRows` does this once. Each group has its path and its files, and both the check and the request use the groups. Whether a forward file is alone needs no lookup: its group has one file.

### 2. `pairedFiles.ts` did two things (changed)

It knew about table columns as well as about pairs. Grouping is now in `rowGroups.ts`, and `pairedFiles.ts` only knows what the files of a sample mean. It has three functions: which indicators are allowed, what the files of a sample are, and which samples don't fit together. The indicators were listed twice, once to read them and once for the message. Now there is one table.

### 3. `void this.hotData` (changed)

`validRules` read errors that `hotData` writes into the rules, so it had to make sure that `hotData` ran first. `applyRules` already knew whether a rule failed, and now returns it as `hasRuleError`. `validRules` reads that.

`rule_builder_empty_identifiers_25_1` goes further and returns a status for each rule. Where the two meet, its version should win.

### Checks

- **Old against new:** 900 random tables gave the same messages and the same requests before and after the change. They had links and history datasets, up to three list levels, several collections, and good and bad indicators. Where a table has several errors, another one may be shown first.
- **Tests:** the 12 component tests and the two Selenium tests of the branch pass, and so do four older Selenium tests that build lists with rules.
- **Speed:** opening and sending 20,000 rows took 0.5 s, and 0.7 s before.
- **Merging:** 26.0 and 26.1 merge cleanly. `dev` has the same two small conflicts as before, in the imports and the alert. `buildRequestElements` is the same in all of them.
- **With `rule_builder_empty_identifiers_25_1`:** one new one-line conflict, in what `applyRules` returns. `mappedColumnsExist` ends up in the file twice after a merge, without a conflict, as it did before. One copy has to be deleted by hand.

</details>
