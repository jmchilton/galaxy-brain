# Implementation debrief

**STATUS: BLOCKED, on a scope decision.** The branch fixes the issue, but it also made something worse. If a pasted row lacks its last cell, and that is the Type, Galaxy used to detect the type. Now the dataset is stored without one, and nothing says so. The repair is small and sketched, but both allowed scope expansions are used, so John decides.

Base `release_25.1` (`a8120bf2f91`), head `9b8757e0440`, 8 commits, pushed. No PR, and the [prepared issue](../../../issues_incubator/incubating/empty_list_identifier_becomes_none/index.md) isn't filed.

## What it does

Rule-based Data Import no longer puts samples without an identifier into a list called "None". The form names the rows after the rules were applied, by position and link, and its button stays disabled until they are completed or filtered out. The same goes for rows without a collection name or a link. The parser and the API are unchanged.

## The decision

**Should the repair go into this branch?** I recommend yes. The third [scope evaluation](scope_evaluation.md) says that it must, before a merge.

- **What:** leave empty optional cells (Type, Genome, Name, Info, tags) out of the request, about 20 lines. It also repairs workbooks with an empty Type cell, which are wrong in 25.1 already. A one-line correction goes along: after an uneven "Split Column(s)", the tool form of Apply Rules can refuse valid rules.
- **How:** the [sketch](subagents/optional_cells_sketch.md) applies to the head. It was tried outside Jest only.
- **What still applies:** all reviews and tests of the other parts.
- **What would remain:** tests for the repair, one changed check in `RuleDefinitions.test.ts`, a short review, and the browser test again.

## Choices

- **Base `release_25.1`:** the oldest supported release with the bug, and the fix is only in the client.
- **Empty means no cell, no text or only spaces.** Short pasted rows are filled up first. Otherwise a rule's new column lands in the identifier column of such a row.
- **With pairs, the message doesn't offer filtering as an equal choice,** as it can leave incomplete pairs, which Galaxy stores without a message.
- **Errors of rules are no longer written into the rules.** That kept the button enabled after a rule failed, and saved the errors with the tool's parameters.
- **A rule on a column that is gone counts as failed.** Before, the form froze, or samples got names like `s1undefined`.
- **Apply Rules** still accepts empty identifiers. It now refuses broken rules right away, in its editor and in the tool form.

## Scope

| Evaluation | Result | Version before it |
| --- | --- | --- |
| [First](earlier_drafts/1/scope_evaluation.md) | Expanded: [collection names and links too](implementation_rescope_debrief.md) | [original scope](alts/original_scope.md) |
| [Second](earlier_drafts/2/scope_evaluation.md) | Expanded: [rules that can't be applied](implementation_rescope_debrief_2.md) | [first expansion](alts/expansion_1.md) |
| [Third](scope_evaluation.md) | Wants one more repair, not done | – |

## Other questions for John

1. **Cells with only spaces become empty before the rules.** The filter for empty cells then finds them, but a rule can't use such a cell as a separator any more. Codex raised this three times. I'd keep it.
2. **Existing datasets with an empty collection name are refused too.** Before, they gave a collection without a name. The PR should say so.
3. **Found on the way, each needs its own issue:**
   - Sample sheets lose a sample if two links end in the same file name. `fetch_import_failures_26_2` lists this too.
   - With the optional pair indicator, a sample with only a forward file is stored empty.
   - "URL" in the metadata menu for remote files always fails.
   - SHA512 columns are ignored, because of the typo `hash_sha515`.

## Merging

Trial merges with `git merge-tree`:

| With | Conflicts |
| --- | --- |
| `release_26.0` | Import lines of `Form/utilities.js` |
| `release_26.1` | None |
| `release_26.2` | Two lines of `RuleDefinitions.test.ts` |
| `dev` | The same, and import lines of `RuleCollectionBuilder.vue` |
| `fetch_import_failures_26_2` | `RuleDefinitions.test.ts`, as with 26.2. None in `RuleCollectionBuilder.vue`. Two Python files conflict too, but they do with plain `release_25.1` as well |

Git doesn't show what else must change from 26.0 on:

- **Jest to Vitest:** `RuleCollectionBuilderIdentifiers.test.js` (imports, `vi`, `@tests/vitest/helpers`) and `jest.spyOn` in `RuleDefinitions.test.ts`.
- **Browser test:** `select2_set_value` is now `select_set_value`. In 26.2 the `upload_rule_*` helpers are gone and the button belongs to the wizard, and `client/src/utils/navigation/schema.ts` must be generated again.

## Checks

| Check | Result |
| --- | --- |
| Jest, the files next to the changes | 90 passed. Each commit passes with its own tests |
| `vue-tsc`, ESLint, prettier, black, isort, ruff, mypy on the changed files | No errors |
| Python test of the shared rule cases | Passed |
| Selenium, all 21 tests that use rules | 19 passed, the new one among them. `test_rendering_rules_workflow_1` and `test_execution_with_rules` failed, and they fail the same way on the base. The workflow run says that the tool `random_lines1` is missing on the test server |
| Fork CI | Pending, no failures yet |

No performance check: the branch has no queries, endpoints or polling. Not tested in a browser: the messages of the two expansions, and the import wizard.

## Reviews of the last round

[Second expansion](subagents/rescope_review_2.md), [test challenges](test_challenges_debrief.md), [browser test](polish_e2e_tests_debrief.md), [Codex](codex_review.md), [strict quality review](thermo_nuclear_review.md), [refactoring](baseline_refactor.md), [screenshots](screenshot_debrief.md). Earlier rounds are in `earlier_drafts/1/` and `earlier_drafts/2/`. Some name commits from before the last rearrangement.

## Snapshot

```
created differential-review/snapshots/20270101T124929Z-hardening-9b8757e0440f.json
  hardening @ 9b8757e0440f vs origin/release_25.1 (merge-base a8120bf2f917)
  since 20270101T113120Z-implementation-82fcac514ff8:
    commits: 0 same, 0 rebased, 0 changed, 8 new, 3 dropped
    hunks:   2 carried, 6 changed, 25 new, 6 dropped
    new     c25856bec0b5 Baseline tests for the rule builder's Create button
    new     ed9c468148ce List the rule builder's link columns in one place
    new     4cc631981808 Keep the errors of rules out of the rules
    new     d704baa30c03 Fill up short pasted rows in the rule builder
    new     87d472a0f660 Report rules that can't be applied like other failed rules
    new     161cd2b34265 Report mapped columns that don't exist at once
    new     5ca7f2ab24f2 Refuse rows without an identifier in the rule builder
    new     9b8757e0440f Refuse rows without a collection name or link in the rule builder
```
