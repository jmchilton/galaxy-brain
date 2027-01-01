Run via Claude Opus 5.6 at high effort.

# Scope evaluation

**Recommendation: a modest expansion.** Keep everything in the branch and add two fixes, each in a commit of its own:

1. **Automatic pairing must not join files of different samples.** This is item 1 of the known problems, but worse than described: `s_12_1.fq` is paired with `s_22_1.fq`, and the sheet opens as if all were well.
2. **Use the value of a cell that is still open when Import is clicked** (item 2). One line.

The other six items stay out.

## Possible Decompositions

The branch has about 610 added lines, of which about 400 are tests. It could be split like this, in this order:

| PR | Contains |
| --- | --- |
| 1 | Pairs reach the sheet (picked from 26.1), and the pairing fix, if added |
| 2 | The two refactorings, unique names, and given names of pairs |
| 3 | Refusing missing or repeated names, the `Name` column, the open cell, if added, and the browser tests |
| 4 | Using a sheet that is dropped on the open one. It needs the first refactoring |

PRs 2 and 3 only solve the issue together.

## Recommended: add the pairing fix and the open cell

Automatic pairing prefers the last `_1` or `_2` in a name, and only pairs files that have it in the same place. The sheet takes over a typed value when its cell loses focus.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes the worst result in the issue, one sample's values with another's files, where it has a second cause</li><li>Also fixes the list builders, which use the same function</li><li>A user who is told to change a repeated name can click **Import** right after typing it</li></ul> | <ul><li>Changes automatic pairing everywhere, so the PR is no longer only about sample sheets</li><li>About 35 more lines of code, plus tests</li></ul> |

<details><summary>The pairing problem</summary>

Galaxy removes the first `_1` from one name and the first `_2` from another, and pairs them if the rest is the same. `s_12_1` and `s_22_1` both become `s2_1`.

I pasted links into the real form in a component test, with the code of this branch:

| Pasted | Sheet |
| --- | --- |
| Both files of `s_12` and of `s_22` | ❌ `s_12_1` with `s_22_1`, and `s_12_2` with `s_22_2` |
| `s_1_1`, `s_2_1`, `s_1_2`, `s_2_2`, in this order | ❌ `s_1_1` with `s_2_1`, and `s_1_2` with `s_2_2` |
| `day_1_rep_1` and `day_2_rep_1`, both files of each | ❌ The two days are paired with each other |
| Both files of `s_12` and of `s_13` | No pairs. The sheet is empty, or has four single files if it allows those |

In the first three cases every file has a partner, so the form skips the step that shows the pairs. With `sample_1` to `sample_24`, 10 of the 19 pairs are wrong and 10 files are left over.

Names such as `SRR100_1`, `s12_1` and `sample_12_R1` are paired correctly. The functions give the same results on 26.0, 26.1, 26.2 and `dev`.

The known problem said that `sample_12_1.fq` and `sample_13_1.fq` both become `sample`. The sheet doesn't get that far, because these files aren't paired. The upload form of 26.1 pairs files by their order and uses the same function for names, so it should show that problem. I didn't run it.

</details>

<details><summary>What the expansion contains</summary>

**Pairing**

- **`client/src/components/Collections/pairing.ts`:** a first round of pairing in `autoDetectPairs` that compares names with their last match marked. Two names are only the same if the match is in the same place. The two existing rounds follow, for files that are left. They are still needed for names like `reads_1_sample_12`. `_guessNameForPair` uses the last match in the same way.
- **`pairing.test.ts`:** the four cases above, 24 numbered samples, and `reads_1_sample_12` with `reads_2_sample_12`, which must still pair.
- **`SampleSheetIdentifiers.test.ts`:** one case, `s_12` and `s_22`, with the links and names of the rows.
- **Not in `auto_pairing_spec.yml`.** A Python test reads it too, and its `auto_pair` fails on such names. Only that test uses `auto_pair`.

I tried this in a scratch copy. All the cases above came out right, and the component tests in `Collections` passed. It doesn't help if the real partner is missing: `s_12_1` and `s_22_1` alone are still paired, as today.

**Open cell**

- **`client/src/components/Collections/sheet/SampleSheetGrid.vue`:** `:stop-editing-when-cells-lose-focus="true"`, as in `fetch_import_failures_26_2`.
- **`test_workflow_run_inputs.py`:** in the test for repeated identifiers, type the new name and click **Import** without Enter. This needs a browser, as the component tests replace the grid. I didn't try it on 25.1.

**Merging forward**

| | 26.0 and 26.1 | 26.2 and `dev` |
| --- | --- | --- |
| `pairing.ts` | No conflict | One small conflict, where `let` became `const` |
| Open cell | No conflict expected | The sheet is taken from 26.2 anyway. Keep the line, unless `fetch_import_failures_26_2` has brought it |

The branch already conflicts in five client files on 26.2 and `dev`. The expansion adds `pairing.ts`.

[A prepared issue](../../../../../issues_incubator/incubating/paired_list_identifier_only_extension/index.md) about pairs named `.fasta` would change `_guessNameForPair` too.

</details>

## As implemented

Each row gets its own name, and a sheet with missing or repeated names isn't sent. Given names of pairs and dropped sheets are used, and a `Name` column is ignored.

| Pros | Cons |
| --- | --- |
| <ul><li>Solves the issue for sample sheets</li><li>Reviewed and tested</li></ul> | <ul><li>Automatic pairs can still mix two samples, now with names that look fine</li><li>After the message about a repeated name, a corrected name is ignored if its cell is still open, and the same message comes again</li></ul> |

## Contract to names and the check

Leave out dropped sheets, and perhaps the given names of pairs.

| Pros | Cons |
| --- | --- |
| <ul><li>Smaller</li></ul> | <ul><li>Dropped sheets would import the old rows again, and given names would be lost</li><li>Both are fixed and tested</li></ul> |

The `Name` column can't be left out: samples would still be lost.

## Expand to all eight items

| Pros | Cons |
| --- | --- |
| <ul><li>Fewer known problems on 25.1</li></ul> | <ul><li>Three items are already fixed in later releases, and the sheet's code would be dropped in the merge to 26.2</li><li>Two items are choices, not bugs</li><li>Adds server code to a client branch</li></ul> |

## The eight items

| | Item | | Why |
| --- | --- | --- | --- |
| 1 | Automatic pairing | **In** | Mixes the files of two samples without a message |
| 2 | Open cell | **In** | One line, and the new message leads straight to it |
| 3 | Sheets without columns | Out | Fails, but loses nothing. Fixed since 26.0, not only on `dev` |
| 4 | Data landing page | Out | Belongs with the server check, which is John's decision |
| 5 | References to a renamed identifier | Out | The server refuses the import. Fixed in 26.2 |
| 6 | Spreadsheet dropped on a sheet from a collection | Out | Can't be imported, but mixes nothing up. Fixed in 26.2 |
| 7 | `reads_2` looks like a reverse read | Out | `_2` is the best choice on 25.1 |
| 8 | `a` and `a ` | Out | Galaxy stores both |

<details><summary>Details for the items that stay out</summary>

- **3, sheets without columns:** the server drops the empty row and then asks for its length. Commit `5d30ebe5883` fixes it, and is in 26.0, 26.1 and 26.2. It can be picked to 25.1 as a separate PR, but one import has to change, because 25.1 doesn't have that module.
- **4, data landing page:** another site writes these requests. On 25.1 the page shows a sample sheet only as raw data, so the user couldn't correct a name. For nested lists, repeated names can be fine. A check when the request is made tells the right person.
- **5, references:** on 25.1 the server says that the old name "was not in the list of valid element identifiers". The fix would be about ten lines in code that 26.2 replaces. If two rows share the name, it's also unclear which one a reference means. This is the next one to add if John wants more, because the new message asks people to rename rows.
- **6, dropped on a sheet from a collection:** confirmed in a component test. The sheet then sends names and values without links. Before this branch it couldn't be imported either. 26.2 matches the rows with the collection by name.
- **7, `_2`:** on 25.1 a column that refers to other samples refuses brackets, so `reads (1)` couldn't be used there. `_1` looks like a read as well. The links are beside the names, and the names can be changed.
- **8, spaces:** refusing these would stop imports that work today.

**Also seen:** the server names pairs in uploaded workbooks for lists in `paired_element_list_identifier`, and calls both `sample_12` and `sample_13` `sample`. Sample sheets don't use it, and I didn't follow what happens to such a list. It needs its own row in the findings triage.

</details>
