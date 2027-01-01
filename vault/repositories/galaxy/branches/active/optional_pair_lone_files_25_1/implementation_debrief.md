# Implementation debrief

**STATUS: READY.** The last scope evaluation keeps the scope, and no review left anything that blocks the branch.

Base `release_25.1` (`41ee2dc2dd0`), head `cc7814b252d`, 9 commits, pushed. No PR, and the [prepared issue](../../../issues_incubator/incubating/optional_pair_lone_file_dropped/index.md) isn't filed.

## What it does

With "Optional Paired-end Indicator", the rule builder stored a sample with only one file as an empty element, and could hardly build such a list from history datasets.

- **A lone forward file becomes `unpaired`,** from links, history datasets and in Apply Rules, at any list depth.
- **History datasets:** lists of pairs, with or without lone files, can be built from them.
- **Samples that don't fit together are named before the click,** and the button is disabled. That covers a reverse file without a forward file, and an unpaired file beside a paired one.
- **Unknown or repeated pair indicators, repeated identifiers and missing columns** are in the same list of problems. Before, they led to an error page after the click, which has no way back in the wizards.
- **A rule that fails** always disables the button. The list of problems can't be closed any more, as new messages stayed hidden.

Newly refused are samples that don't fit together, which lost a file before, and tables with a failed rule that the button let through.

## Questions for John

| Question | My recommendation |
| --- | --- |
| A sample with only a reverse file: refuse it, or make it `unpaired`? | **Refuse, as now.** More likely a file is missing or a row is wrong. The message says how to fix it |
| Should the server refuse samples that don't fit together? It still drops such files without a message, through the API and in Apply Rules | **Yes, on `dev`, as a separate change.** It changes what the API accepts |
| Is `release_25.1` still the right base? | **Yes, while it takes PRs.** It merged ordinary fixes up to 2027-01-01. The next base would be 26.0, where the branch merges without conflicts |

## Scope

One of two allowed expansions was used.

| Evaluation | Result | Version before it |
| --- | --- | --- |
| [First](earlier_drafts/1/scope_evaluation.md) | Expanded: [all identifier problems before the click, and Apply Rules without a list](implementation_rescope_debrief.md) | [original scope](alts/original_scope.md) |
| [Second](scope_evaluation.md) | As implemented | – |

## Merging

Trial merges of `cc7814b252d`:

| With | Conflicts |
| --- | --- |
| `release_26.0`, `release_26.1` | None |
| `release_26.2`, `dev` | `RuleCollectionBuilder.vue` |
| `rule_builder_empty_identifiers_25_1` | `RuleCollectionBuilder.vue`, `rule-definitions.js` |
| `fetch_import_failures_26_2` | `RuleCollectionBuilder.vue`, `test_uploads.py`. Two more Python files conflict with plain `release_25.1` too |
| `import_checksum_columns_25_1`, `sample_sheet_unique_identifiers_25_1`, `collection_bad_checksum_25_1` | None |

**With `rule_builder_empty_identifiers_25_1`,** the second branch to land has to change more than the conflicts:

- **Report an empty cell once.** Add `identifierProblems` only if `emptyCellMessages` is empty. Otherwise the same row is reported twice, with different advice.
- **Failed rules:** take that branch's `ruleStatuses` in both `applyRules` and `validRules`. Mixing the two versions would count failed rules as valid.
- **`mappedColumnsExist`** ends up in the file twice, without a conflict. Delete one.
- **Its message about filtering out rows** warns of incomplete pairs. With the optional indicator, filtering out a reverse file now makes the forward file `unpaired`, and filtering out a forward file is refused. Check that the wording still fits.

**From 26.0 on,** the client tests use Vitest, so `RuleCollectionBuilderPairs.test.js` has to be adapted even where nothing conflicts. In 26.2 and `dev`, keep the new `GAlert`, without `dismissible`. The browser test needs 26.2's steps for the upload form.

## Found on the way, not in this branch

- **"Hide original elements" seems to have no effect** for the rule builder in the list wizard: the originals are always hidden. From reading `ListWizard.vue`, and the same on `dev`. About two lines, for a PR of its own.
- **Lists of pairs on the data landing page** end in "Error processing table" on 25.1 to 26.2. Fixed on `dev` by [#25489](https://github.com/galaxyproject/galaxy/pull/25489), so it needs a backport.
- **Three checks for an error state in `createCollection`** aren't needed any more. They stay, because removing them causes conflicts with 26.0 and 26.1. They can go on `dev`.

## Checks

| | Result |
| --- | --- |
| Client tests for the rule builder's pairs | 14 pass. With the old form, the 5 baseline tests pass and the other 9 fail |
| Each commit with its own client tests | Passes |
| API tests for Apply Rules | All 13 pass. With the old server code, only the new one fails |
| Browser, Selenium, freshly built client | The two new tests pass at the head. Before the last refactoring, they and the 17 older tests that use the rule builder form passed |
| Old form against new | 600 random tables gave the same requests, apart from the intended changes. 20,000 tables gave the same messages before and after the last refactoring |
| Types, lint, formatting | `vue-tsc`, ESLint, prettier, black, isort, ruff, flake8 and mypy pass |
| CI on the fork | queued on 2027-01-01, no result yet |

Not run: the performance step, as the branch has no queries, endpoints or polling. 20,000 rows took 0.5 s to check in the first round, and 0.7 s before the branch.

## Snapshot

```
created vault/repositories/galaxy/branches/active/optional_pair_lone_files_25_1/differential-review/snapshots/20270101T223754Z-hardening-cc7814b252dd.json
  hardening @ cc7814b252dd vs origin/release_25.1 (merge-base 41ee2dc2dd02)
  since 20270101T213831Z-implementation-932b608286eb:
    commits: 0 same, 2 rebased, 6 changed, 1 new, 0 dropped
    hunks:   14 carried, 6 changed, 3 new, 2 dropped
    changed 628ffaa56bfc Baseline tests for pairs in the rule builder (1 differing hunk)
    changed 336eb452b7f1 Group the rule builder's rows before nesting them (2 differing hunks)
    new     f8644a669d81 Derive the rule builder's button from its list of problems
    changed f0ed9e41ec39 Disable the rule builder's button when a rule fails (0 differing hunks)
    changed eea43ff507e0 Keep files without a partner in paired_or_unpaired lists (8 differing hunks)
    changed 9b08bcb96af1 Report wrong identifiers before the rule builder's button is clicked (9 differing hunks)
    changed cc7814b252dd Make a lone forward file unpaired in Apply Rules without a list (1 differing hunk)
```
