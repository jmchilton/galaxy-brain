# Implementation review: what was acted on

Findings 1 to 5 and the wording of 7 are fixed. Rows of pasted data are filled up to the same length and cells with only spaces become empty (1, 4); an edited rule is replaced, so the error goes away (2); the row check skips columns that don't exist, so the existing "undefined columns" error shows (3); the imports and the new property were placed so that the branch merges into 26.0 to 26.2 without conflicts (5); the message names the column (7).

Not acted on:

- **Apply Rules refuses to save while a rule fails (6).** Kept. The form was always meant to do this, and already did after the next change. The comment now gives the reason for not checking identifiers there.
- **The warning can be dismissed.** It was like that for all messages.
- **The E2E test needs DNS.** Other tests that run in CI need the network too.

<details><summary>Full review</summary>

Run via Claude Opus 5.6.

## Review of rule_builder_empty_identifiers_25_1

Reviewed `a8120bf2f91...f9ce579a774`. The check is right in principle and covers every way into the builder. I would fix 1 to 3 before the PR. Each is small.

**How it was checked.** "Ran" means a temporary Jest file that mounted the component as it is at HEAD and at the base commit side by side. It is removed from the worktree and kept in `/var/tmp/empty_list_identifier/review/ReviewTmp2.test.js`. "Read" means source only. I ran no server, browser or E2E test. While I worked, `RuleCollectionBuilder.vue` got an uncommitted edit in the worktree that wasn't mine (it moves the import and one computed property); line numbers are for HEAD.

## Problems

### 1. A short row still gets a wrong identifier silently as soon as a rule adds a column

`client/src/components/RuleCollectionBuilder.vue`, `hotData` (raw branch); `RuleBuilder/rule-definitions.js:610`

Rules append to the end of each row. If a pasted row is one cell short, the appended value lands in the identifier column, and the new check sees a filled cell.

Ran: rows `[url1, s1]`, `[url2]`, `[url3, s3]`, rule "Row Number", identifier in column B. There is no message, the button is enabled, and the request names the samples `s1`, `2`, `s3`. Base does the same, so it isn't new, but it is the bug this branch is about, and the branch sets out to handle short rows. The only hint is the general "Rows contain differing numbers of columns" text.

Related, ran: if the *first* row is the short one, the table has only column A, because `colHeadersFor` uses `data[0]`. A mapping to B then reports row 1, but the person can't select B in any rule.

**Fix:** pad raw rows to the longest row with `""` where `hotData` builds `data` (and `columns`). Then the `?.` in the emptiness filter isn't needed, and the client filter stays the same as `rules_dsl.py`.

### 2. "Allow regular expression unmatched" can now leave the button disabled for good

`RuleCollectionBuilder.vue:1148` (`validRules`), `handleRuleSave`

`validRules` now depends on `hotData`, which is only recomputed when a reactive property changes. Rules from before April 2025 (`8e3e86a7060`), or typed as JSON, can lack the `allow_unmatched` key. Ticking the box adds the key to an observed object, which Vue 2 doesn't notice.

Ran: rule `{type: add_column_regex, target_column: 1, expression: "a."}` with one row that doesn't match. Edit it, tick the box, save. The rule holds `allow_unmatched: true`, but "There is an error with one of your rules." stays and the button stays disabled. At base the button was enabled throughout. For Apply Rules that is a regression: Save used to store the corrected rule, which the server applies properly (the last part is read, not run). Any other edit that Vue notices gets out of it.

**Fix:** in `handleRuleSave`, save into a copy and replace it: `this.rules.splice(this.activeRuleIndex, 1, copy)`. That also refreshes the table. Vue 3 on `dev` doesn't have the problem.

### 3. The message is wrong when the mapped column doesn't exist

`RuleCollectionBuilder.vue:1189`

Every row is then reported as lacking an identifier.

Ran: a "Basename" rule makes column B, B is the list identifier, and the rule is removed. Result: "Some rows have no identifier: row 1 (...), row 2 (...)". The advice to filter rows can't help. The same should happen with a saved rule set applied to a narrower table (read). At base, the button led to "You have undefined columns in your rules." That message can't be reached for these cases now.

**Fix:** skip the row check if an identifier column is `>= colHeaders.length`, and either let the existing error appear or, better, add it as its own validity message.

### 4. The advice to filter out the rows fails for cells with only spaces

`RuleBuilder/emptyIdentifiers.ts:8`, `rule-definitions.js:610`

The check trims; the "On Emptiness" filter doesn't, in the client or in `rules_dsl.py`. Ran: identifier `" "` plus the emptiness filter on that column. The row stays and so does the message. Workbook cells with a space arrive untrimmed (read: `_load_row_data`, `forBuilder`).

**Fix:** turn whitespace-only raw cells into `""` in the same place as the padding in 1. Don't change the filter's meaning: saved Apply Rules use it on the server.

### 5. Merging forward needs work

- **Conflict, ran `git merge-tree`:** `RuleCollectionBuilder.vue` conflicts with 26.0, 26.1, 26.2 and `dev`, only in the import block. The uncommitted edit in the worktree merges into 26.0 without a conflict (ran `git merge-file`), so keep it. It also swaps `validIdentifierColumns` and `rowsWithoutIdentifier`; check that this is meant.
- **The Jest file merges cleanly but can't run on 26.0 and later (read).** It uses the `jest` global and `tests/jest/helpers`; there it must be `vi`, explicit Vitest imports and `@tests/vitest/helpers`. Nothing will flag this during the merge, so say so in the PR.
- `dev` is on Vue 3 and `GAlert`. Shallow stubs may not render the alert's content there, so the `.alert-area li` lookups may need a real alert. Not tried.

## Decisions to confirm

### 6. Apply Rules now refuses to save when a rule fails on the preview

Ran: a regular expression that doesn't match the selected collection. Save was enabled at base and is disabled at HEAD. The tool would fail on that collection too, so this is defensible, and `validRules` was always meant to do it. But the new comment at line 1190 gives "this one is a preview" as the reason not to check identifiers, and the same reason applies here. Choose one, and mention the changed behaviour in the PR.

### 7. Message wording for a bench scientist

- With a paired-end indicator missing but the list identifier present, it still says "no identifier" (ran). Naming the column would help: "Column C (Paired-end Indicator) is empty in row 2 (...)". Base refused these rows too, after the click, with "Unknown indicator () ...".
- "with a rule, or filter out these rows" could name the menu: Filter, "On Emptiness".

## Optional

- **Dismissed warning.** The alert can be closed, and it only returns once all messages are gone. Ran: close it while "Name the collection." shows, then type a name. The row message is still due but hidden, and the button's tooltip says "see alerts above". This was so before, but the alert is now the only place that names the rows. Dropping `dismissible` would do.
- **E2E needs DNS.** `_fetch_util.py:170` resolves `example.org` even for deferred URLs (read). Nothing is downloaded. The neighbouring tests with outside URLs are marked `local`; this one runs in CI.
- **Unit tests.** "imports rows that all have identifiers" adds little beside "looks at the rows after the rules".

## Checked, no problem found

- **Ways in.** Pasted table, dataset as table, workbook, remote files, FTP, datasets and library datasets all go through `hotData` and `validInput`. The modal uses the button; both wizards use the `validInput` event (read). Importing datasets rather than collections is not checked, correctly.
- **Refusing what worked.** Apart from 2, 3 and 6, only imports that would have made an element called `None`, `undefined` or blank are refused. Numeric `hid` identifiers pass (ran). Rows all filtered out give no message (ran).
- **Paired data.** An empty indicator was never accepted for `paired` or `paired_or_unpaired` (read).
- **Cost.** With 50,000 rows, half without an identifier: 34 ms for the check and 22 ms for the message, next to 34 ms for `hotData` (ran once each, in Jest). They are cached, so typing a name doesn't repeat the check (read).
- **Rule errors from `hotData`.** This is a real fix: `rule.error` was added to rules non-reactively, so at base a failing rule left the button enabled (ran).
- **Emptiness filter.** It matches `rules_dsl.py` for strings. Missing cells can't be pasted into the server's version (read).
- **E2E test.** The selectors, helper, hid, `deferred` state and history wait all fit the 25.1 code (read). I expect it to pass.
- The branch's own Jest file passes, 7 of 7 (ran, with the uncommitted edit in place).

</details>
