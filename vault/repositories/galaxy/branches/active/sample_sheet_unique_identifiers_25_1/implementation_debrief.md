# Implementation debrief

**STATUS: BLOCKED, on one small decision.** The branch works and went through three hardening rounds. The third scope evaluation would still add one convenience, and both allowed expansions are used, so it's John's choice.

Base `release_25.1` (`41ee2dc2dd0`), head `449660d027a`, 14 commits, pushed. No PR, and the [prepared issue](../../../issues_incubator/incubating/sample_sheet_repeated_identifiers/index.md) isn't filed.

## The decision

**Should an uploaded sheet get names for the rows that have none, as a pasted table does?** Today **Import** refuses such a sheet and says which row lacks a name. Nothing is lost.

| Option | |
| --- | --- |
| **Merge as it is** (my recommendation) | The issue is solved. The names can follow in a small PR |
| Add it here | About ten lines and a test, sketched in the [third evaluation](scope_evaluation.md). It needs another short review |

## What it does

- **Names:** samples from files with the same name are numbered, `quant` and `quant_2`, and no longer replace each other. Names stay visible and can be changed.
- **Check before the import:** a sheet with a missing or repeated name isn't sent, and a message says which rows.
- **Given names of pairs** are kept, also if the pasted table has more columns. A `Name` column in an uploaded sheet no longer breaks the form.
- **A sheet dropped on the open sheet** replaces its rows, and **Import** uses a cell that is still open.
- **Automatic pairing** no longer joins files of different samples, such as `s_12_1.fq` and `s_22_1.fq`. **This changes the forms for lists of pairs too, and the PR should say so.**

## Other questions for John

| Question | My recommendation |
| --- | --- |
| Should `POST /api/tools/fetch` refuse repeated names? Other clients can still lose samples | **Yes, on `dev`, as a separate PR.** It changes the API, so not in a release |
| Keep the commit that stops pairing names that are 99% the same, `c797e084859`? | **Keep.** In simulations it only removed wrong pairs, apart from very long names with the read in two places. It can be dropped by itself |
| The second sample of a `reads.fq` is called `reads_2`, which can look like a second read. Use another form? | **Keep it.** The name can be seen and changed before the import |
| Is `release_25.1` still the right base? | **Yes, while it takes PRs.** Its 12 months of security support ended in December. The next base would be 26.0 |

## Known limits of pairing

- **`reads_#_sample_N` can be worse than on 25.1** (`#` is the read). With exactly two samples the pairs are wrong. With three samples and 10% of the files missing, 63 of 300 simulated lists had wrong pairs, and none on 25.1. Names that end in the read are much more common, and there 25.1 was wrong in 144 of 300 lists, and this branch in 2.
- **Custom filters that end in a digit** only match whole numbers. `a_1001.fq` and `a_2001.fq` need `_1001` and `_2001`.
- The [Codex reviews](codex_review.md) list rarer cases.

## Scope

| Evaluation | Result | Version before it |
| --- | --- | --- |
| [First](earlier_drafts/1/scope_evaluation.md) | Expanded: [automatic pairing, and the open cell](implementation_rescope_debrief.md) | [original scope](alts/original_scope.md) |
| [Second](earlier_drafts/2/scope_evaluation.md) | Expanded: [no pairs of names that are only nearly the same](implementation_rescope_debrief_2.md) | [similar names](alts/similar_names.md) |
| [Third](scope_evaluation.md) | Would expand: names for uploaded sheets | – |

**Upload into a list** loses files with the same name too. That form first appears in 26.1, so it needs its own branch there. It can use the numbering in `sheet/identifiers.ts` after this branch has merged forward.

## Merging forward

Trial merges of `449660d027a`:

| With | Conflicts |
| --- | --- |
| `release_26.0` | `test_workflow_run_inputs.py` |
| `release_26.1` | The same, `pairing.ts`, `workbooks.ts`, `navigation.yml` |
| `release_26.2`, `dev` | `SampleSheetWizard.vue`, `DisplayCollectionAsSheet.vue`, `pairing.ts`, `SampleSheetGrid.vue`, `useSampleSheetGrid.ts`, `workbooks.ts` |
| `fetch_import_failures_26_2` | Those six. Two more conflict with plain `release_25.1` too |
| `import_checksum_columns_25_1` | `SampleSheetGrid.vue` |
| `rule_builder_empty_identifiers_25_1`, `collection_bad_checksum_25_1` | None |

I resolved the merge with `fetch_import_failures_26_2` in a scratch copy, just before the last small fix. 185 of 189 client tests passed, and the other four need new expectations. No browser test ran there.

<details><summary>How to resolve it from 26.1 on</summary>

- **`pairing.ts`:** take this branch's side. Git leaves two functions called `filterRegExp` without a conflict: make them one, which returns `MATCH_NOTHING` if the filter isn't valid, and this branch's expression otherwise.
- **`useSampleSheetGrid.ts` and `DisplayCollectionAsSheet.vue`:** take 26.2's.
- **`SampleSheetGrid.vue`:** take 26.2's. Add `identifierProblem(rowData.value)` after the check for missing links, and leave columns of type `name` out of the extra columns. Keep `stop-editing-when-cells-lose-focus`.
- **`workbooks.ts`:** remove `withAutoListIdentifiers`, which is in `identifiers.ts` now, and keep the rest of 26.2.
- **`SampleSheetWizard.vue`:** join the imports, and keep 26.2's code for pasted headers.
- **`navigation.yml`:** keep only 26.2's `toast`.
- **Client tests** need Vitest: `ag-grid-vue3` in the mock, and `modelValue` instead of `rowData`.

The four tests:

| Test | Change |
| --- | --- |
| "fills the sheet with a pasted two-column table as is" | Rows now have a name as third value |
| "names the rows that lack a link" (`fetch_import_failures_26_2`) | One row has no name, so the import is refused |
| "keeps the columns after the identifiers for the spreadsheet" (this branch) | 26.2 only sends the links and the name |
| "imports nothing until each sample has its own identifier" (this branch) | 26.2 shows one more error after the import |

</details>

## Worth an issue

- **The server gives `sample_12` and `sample_13` the same name, `sample`,** when it reads a workbook for a list of pairs. The rule builder then stops with a message about duplicates.
- **Sample sheets without columns can't be imported on 25.1.** Fixed since 26.0 (`5d30ebe5883`).
- **The data landing page** sends repeated names without a check.
- **A spreadsheet dropped on a sheet that is made from an existing collection** can't be imported on 25.1. 26.2 handles it.

## Checks

| | Result |
| --- | --- |
| Client tests of `Collections` and `Landing` | 58 pass |
| Browser, Selenium, freshly built client | All 17 pass: the four new tests, the older ones for sample sheets, and those for the list builders |
| Types, lint, formatting | `vue-tsc`, ESLint, prettier, black, isort, ruff and flake8 pass. mypy has no error in the changed files |
| Pairing, 15 kinds of names in 200 random orders | Only two numbered lanes after the read are wrong |
| CI on the fork | Started on 2027-01-01, not finished |

Not run: the performance step, as the branch has no queries, endpoints or polling. Accessibility checks were off in the browser tests.

## Snapshot

```
created vault/repositories/galaxy/branches/active/sample_sheet_unique_identifiers_25_1/differential-review/snapshots/20270101T201706Z-hardening-449660d027ab.json
  hardening @ 449660d027ab vs origin/release_25.1 (merge-base 41ee2dc2dd02)
  since 20270101T171645Z-implementation-2f1ebbe36355:
    commits: 0 same, 0 rebased, 3 changed, 11 new, 2 dropped
    hunks:   8 carried, 6 changed, 27 new, 3 dropped
    changed c65e5393ee89 Baseline tests for the identifiers of a sample sheet (1 differing hunk)
    changed d1ba16f2ac73 Fill the sample sheet grid with the pairs the auto-pairing step shows (1 differing hunk)
    new     41e7caeb296d Build the rows of the sample sheet grid as a new list
    new     59a5bae7a066 Name the samples of a sample sheet in one place
    new     5100760bd048 Use a sheet that is dropped on the open sample sheet
    new     909c8e3a649f Give each row of a sample sheet its own identifier
    new     f1b1af103e22 Keep the given names of pairs in a sample sheet
    changed 1aa85bd0fb21 Don't import sample sheets with missing or repeated identifiers (5 differing hunks)
    new     18ded9d5ad4d Ignore a column of file names in an uploaded sample sheet
    new     28c4725900e0 Import the value of a sample sheet cell that is still open
    new     08647bd05fbc Group files by their names to find pairs
    new     08e4ab4e9325 Don't pair files of different samples automatically
    new     c797e0848597 Don't pair files whose names are only nearly the same
    new     449660d027ab Test importing sample sheets in the browser
```
