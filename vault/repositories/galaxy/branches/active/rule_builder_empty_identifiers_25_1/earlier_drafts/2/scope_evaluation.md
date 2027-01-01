Run via Claude Opus 5.6.

# Scope evaluation, second round

**Recommendation: expand by one small thing, then stop.** Make a rule that can't be applied a failed rule, with its error beside it and the button disabled. That covers rules that throw and rules whose column is gone. It's about 15 lines in `rule-definitions.js`, plus tests. This was called a follow-up because it's older than the branch, but that is only half true: **the branch makes it worse.** On the base, a click on the button then does nothing. Now the form, when it opens in a dialog, goes to "Galaxy is waiting for collection creation" and stays there although nothing was sent, and the Apply Rules editor saves the broken rules. The rest of the branch should stay as it is.

Reviewed: `a8120bf2f91..2242f324546`. The [first round](../1/scope_evaluation.md) settled the other options, and its expansion is done.

## Possible Decompositions

The branch adds 564 lines and removes 92. About 160 of the added lines are code, the rest tests and their helpers. In landing order:

| | Commit | Lines (+/-) | Needs |
| --- | --- | --- | --- |
| 1 | `c25856bec0b` Baseline tests for the button | 102 / 0 | – |
| 2 | `ed9c468148c` Refactoring: the link columns in one place | 7 / 25 | – |
| 3 | `95ecf5caa32` A failed rule disables the button, and errors are no longer saved with the rules | 104 / 52 | 1 |
| 3b | *If expanded:* rules that can't be applied are failed rules | about 15 / 1, plus tests | 3 |
| 4 | `53deb522f54` Mapped columns that don't exist are reported before the click | 10 / 18 | 3 |
| 5 | `86a4a813d43` Rows without an identifier are refused | 291 / 10 | 2, 3, 4 |
| 6 | `2242f324546` Rows without a collection name or link are refused | 65 / 2 | 5 |

- **One PR,** reviewed by commit.
- **Two PRs:** 1 to 4 (the form's existing checks work and show early, also for Apply Rules), then 5 and 6 (empty cells).
- **Three PRs:** as above, with 6 on its own.

3b belongs before 4, because 4 removes the line that stopped the click by accident.

## As implemented

Rows that lack a list or paired identifier, a collection name or a link are named, and the button is disabled. Failed rules and mapped columns that don't exist are reported before the click too.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes the issue, and the same bug in the two other columns an import needs</li><li>One check and one kind of message, in its own small module</li><li>Client only. The parser and the API are unchanged</li><li>Reviewed and tested after the last expansion</li></ul> | <ul><li>With a rule that throws, a click in the dialog now leads to a waiting screen that never ends</li><li>The Apply Rules editor now saves such rules</li><li>A rule on a column that is gone can still give wrong names, such as `s1undefined`</li></ul> |

Without the first two cons I'd keep it.

## Expand: a rule that can't be applied is a failed rule (recommended)

`applyRules` gives such a rule an error in `ruleStatuses`, like any other failed rule. Two parts:

- **The rule's column doesn't exist:** "This rule uses a column that doesn't exist." This checks `target_column`, `target_column_0` and `target_column_1`.
- **The rule throws for another reason:** "This rule can't be applied to this data."

| Pros | Cons |
| --- | --- |
| <ul><li>Removes the two things the branch made worse</li><li>Easy to get into: remove a rule that made a column which a filter uses, or pick a "Recently used rule" from another kind of import</li><li>The form no longer freezes: today it still lists the removed rule</li><li>Same bug as the issue: samples imported under a made-up name without a message</li><li>Uses what the branch has. No change in the component</li></ul> | <ul><li>The tool form of Apply Rules also refuses such rules before the run. The server fails on them anyway, unless the collection is empty</li><li>A general `catch` can hide a programming error, so it should log it</li><li>One more sentence in the PR, and another short round of tests</li></ul> |

<details><summary>What was run, and what was only read</summary>

**How:** the form's real code and template from the base and from HEAD, in Vue 2.7 with jsdom, outside Jest. The grid, the rule editors and a few other parts were stand-ins. Scripts: `run.cjs`, `rest.cjs`, `all.cjs` and `spec.cjs` in `/var/tmp/empty_list_identifier/scope2`.

| Ran | Base | HEAD | With the change |
| --- | --- | --- | --- |
| Row number rule makes column C, emptiness filter on C, then remove the first rule | Form frozen, button enabled, removed rule still listed | The same | Error beside the filter, button disabled |
| Click the button then | Nothing happens | Waiting screen, nothing sent | – |
| The same in Apply Rules | Nothing saved | Broken rules saved | Button disabled |
| Rules made for history datasets, reused for a pasted table (the form's own button; in the wizard see below) | Button enabled, click does nothing | Button enabled, click gives the waiting screen | Error beside the first rule, button disabled |
| Concatenate B and a column that is gone, used as identifier | Sends `s1undefined`, `s2undefined` | The same | Error, button disabled |

**Why the click changed:** on the base, `createCollection` looked at the column headers before it set the state to `wait`. That threw first. `53deb522f54` rightly removed that check, and with it this accidental stop.

**Rules on a column that is gone, at HEAD:** two kinds throw (emptiness filter, prefix or suffix). Basename and the regular expression `.*` give the text `undefined`, concatenate appends it. The three other filters drop every row. Sort does nothing.

**In the import wizard** the button is outside the form. There HEAD is better than the base: the wizard gets `undefined` as the form's state, which by reading disables its button. The waiting screen concerns the form in a dialog, where the button is its own: the Rule-based tab of the upload dialog, library datasets and Apply Rules (read).

**The change:** tried as `rule_errors.diff` in the same directory, 15 lines added and 1 removed. All 49 cases with data of the shared rules specification (`rules_dsl_spec.yml`) give the same result as before. A preview without data, with ten kinds of rules, shows no false error. `remove_columns` and `split_columns` aren't checked, because the server accepts missing columns there.

**Merging (ran, this one file):** no conflicts with 26.0, 26.1, 26.2, `dev` or `fetch_import_failures_26_2`, with or without the change.

**Only read:** that the server fails on such rules (`row[target_column]` in `rules_dsl.py`).

**Not run:** Jest, a browser, the tool form.

**Tests to add:** a rule on a missing column, one that throws and one that gives `undefined`. In the form, removing a rule that another one needs.

</details>

**A smaller version** only brings back the early stop, by reading `hotData` before the state is set. That is one line, but it leaves a dead button and a frozen form. I'd use it only if nothing else may change now.

## Expand: a lone forward file becomes unpaired

With the optional pair indicator, a sample that has only a forward file should be imported as `unpaired`, as the indicator's help text says. The [rescope review](../../subagents/rescope_review_1.md) ran this: the sample is stored empty, without a message. `updateUnpairedIdentifiers` in the same component should handle it, but never finds such a sample.

| Pros | Cons |
| --- | --- |
| <ul><li>Silent loss of a sample's file, in the same form</li><li>People could then filter out the missing second link without harm</li></ul> | <ul><li>About how pairs are built, not about empty cells</li><li>Galaxy's workbook for these lists also needs the parser changed, as it always makes `list:paired`</li><li>With only the form fixed, the warning about pairs would need two versions</li></ul> |

Not recommended here. It should get **its own issue, with both halves.** I found no record of it outside this branch's notes. This is from reading the code and that review.

## Contract: drop the last expansion

Leave out commit 6. The version without it is kept as [original scope](../../alts/original_scope.md).

| Pros | Cons |
| --- | --- |
| <ul><li>18 changed lines of code and two messages less</li><li>The PR matches the issue exactly</li><li>Collections without a name stay possible</li></ul> | <ul><li>A merged Collection Name cell still mixes samples without a message</li><li>People who fix their identifiers can still be stopped after the click by an empty link</li><li>The code that decides the message stays, so little gets simpler</li></ul> |

Not recommended. It's the easiest part to take out if a reviewer objects.

## Contract: leave out the checks of rules and columns

Leave out commits 3 and 4. The first round advised against it, and that holds: the new check needs to know whether a rule failed. Leaving out only commit 4 would bring back the accidental stop, but also the error page after the click, and the new check would have to handle missing columns itself. Not recommended.

## Unchanged from the first round

- **Repeated identifiers and wrong pair indicators** before the click, **merged cells** filled in, and **empty names refused on the server:** still follow-ups, for the same reasons.
- **Sample sheets that lose a sample** when two links end in the same file name: still its own issue.
- **The misspelled `hash_sha515`,** found in the rescope review: a one-line bug without any connection to this check, so its own issue.
- **The other Codex leftovers** (spaces, the dismissed alert, old saved errors): no change.
