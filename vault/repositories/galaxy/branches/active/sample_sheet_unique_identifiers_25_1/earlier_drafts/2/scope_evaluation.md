Run via Claude Opus 5.6 at high effort.

# Scope evaluation, second round

**Recommendation: one small expansion. Remove the last pairing step, in a commit of its own.** If files are left over, Galaxy also pairs names that are 99% the same. That joins files of different samples, which this branch is meant to stop. Removing it takes out about 20 lines of code. Everything else stays as it is.

This answers the question at the end of the [thermo-nuclear review](thermo_nuclear_review.md), and John can still say no: the commit can be dropped without touching the others. The [first evaluation](../1/scope_evaluation.md) covers eight other items, and its answers still hold.

## Possible Decompositions

The branch adds about 830 lines and removes 315. About 500 of the added lines are tests.

**Two PRs, by topic**

| PR | Contains |
| --- | --- |
| 1 | Automatic pairing: `pairing.ts` and its unit tests. It works alone, and the list builders gain from it too |
| 2 | The sample sheet: all the rest, with the folders of links for pairing, and the browser tests |

**Four PRs, in small steps**

| PR | Contains |
| --- | --- |
| 1 | Automatic pairing, as above |
| 2 | Pairs reach the sheet (picked from 26.1), and the two refactorings |
| 3 | Unique names, given names of pairs, the check before the import, the `Name` column, the open cell, and the browser tests |
| 4 | Using a sheet that is dropped on the open one. It needs the refactorings in PR 2 |

PR 3 shouldn't be split further: without any one of its first four parts, samples or their names are still lost.

## Recommended: remove the last pairing step

Files are only paired if their names are the same except for the read.

| Pros | Cons |
| --- | --- |
| <ul><li>`s11_1.fq` and `s1_2.fq` are no longer a pair</li><li>The user sees that files are missing. Today a wrong pair can hide it</li><li>Less code, and no wait with thousands of files</li></ul> | <ul><li>Changes automatic pairing on 25.1 once more</li><li>Names of about 100 characters or more that differ in one more character are no longer paired</li><li>The wrong pairs are rare</li></ul> |

<details><summary>Why it's worth it</summary>

I compared the branch with and without the step, in a scratch copy.

**Nothing right was lost.** I used six kinds of names with 24 samples each, in 400 random orders, with no files missing, and with 10% and 25% of them missing. Both versions found every right pair. The nine pairs in `auto_pairing_spec.yml` and the 36 unit and component tests pass without the step.

**It made wrong pairs in three of the six kinds,** and only if files were missing:

| Names | Wrong pairs with 10% of the files missing | Without the step |
| --- | --- | --- |
| `s1_1.fq` to `s24_2.fq` | 3 in 100 lists | 0 |
| `sample_1_1.fq` to `sample_24_2.fq` | 4 in 100 lists | 2 in 100 lists |
| Names of over 100 characters that end in a number and the read | 1 in each list | 0 |

The 2 that remain have another cause: `s_1_1` and `s_2_1` without their partners look like two reads of one sample.

**A wrong pair can hide that files are missing.** The sheet's form skips the step that shows the pairs if every file has a partner. If `s11_2.fq` and `s1_1.fq` were forgotten, the other two become a pair, and the sheet opens as if all were well. I read this in the code and didn't try it in the form.

**Short names are affected because of a fault.** The comparison counts the same letters from both ends, and can count some twice. So `s11` and `s1` are 100% the same.

**Speed:** 3,000 files without partners took 1.7 s with the step and 0.01 s without it.

The limit was raised from 90% to 99% in 2021 (`7cb60ba99ae`). At 99%, the step hardly finds anything but wrong pairs.

</details>

<details><summary>What the commit contains</summary>

- **`client/src/components/Collections/pairing.ts`:** remove `findSimilarName` and the last line of the list of pairs in `autoDetectPairs`. `findPairs` then needs only one way to find a partner, so its first parameter and the `FindPartner` type can go too. `naiveStartingAndEndingLCS` stays, because it makes the names of pairs.
- **`pairing.test.ts`:** make "that lack their other file are not pairs" a list of cases. Add `s11_1.fq` with `s1_2.fq`, `SRR100_1.fastq` with `SRR1000_2.fastq`, and two names of over 100 characters that end in `s5_1.fq` and `s6_2.fq`.
- **`SampleSheetIdentifiers.test.ts`:** one case. Paste both files of one sample with `s11_1.fq` and `s1_2.fq`. The form must show the pairing step, and not go on to the sheet.
- **No browser test.** The form's behaviour doesn't change apart from the pairs.

**Merging forward:** 26.0 to `dev` all have the step. The change is in lines where this branch's side is taken anyway.

</details>

## As implemented

Each row gets its own name, a sheet with missing or repeated names isn't sent, and numbered samples are paired correctly.

| Pros | Cons |
| --- | --- |
| <ul><li>Solves the issue for sample sheets</li><li>Reviewed and tested twice</li></ul> | <ul><li>Can still join two samples if files are missing</li></ul> |

## Contract: give pairing a branch of its own

Take the two pairing commits out, and the browser test for numbered samples.

| Pros | Cons |
| --- | --- |
| <ul><li>Each PR has one topic</li><li>The pairing change also affects the list builders, and would be easier to find</li></ul> | <ul><li>The sheet would still join `s_12_1.fq` with `s_22_1.fq`, now under a name that looks fine</li><li>Both branches would change how the sheet's form pairs links</li></ul> |

**Keep it here.** The issue's worst result is one sample's values with another's files, and wrong pairs are one of its two causes. The branch isn't worse with the change. It has grown, but it is two commits at the end, before the browser tests, so a reviewer can read it alone. The PR should say that the list builders change too.

## Expand to the sheet's remaining timing problems

Block **Import** while a dropped sheet is being read, and stop it if a typed name is refused.

| Pros | Cons |
| --- | --- |
| <ul><li>No import with rows or a name that the user was about to replace</li></ul> | <ul><li>Nothing is mixed up or lost today</li><li>26.2 and `dev` have the same behaviour, so the fix belongs there</li><li>The sheet's code is replaced in the merge to 26.2</li></ul> |

<details><summary>Details</summary>

- **While a dropped sheet is being read:** the old rows are still on the screen and are what is imported. It takes a click within a moment of dropping the file.
- **A refused name:** the message says that the name exists already. The old name is unique, so the sample is stored with its own files and values. Stopping the import would need the form to remember that a cell was refused.
- **Also seen:** if a dropped sheet can't be read, 25.1 shows no message, and the old rows stay. This is fixed in 26.2.

</details>

## Expand to the names that the server gives to pairs

`paired_element_list_identifier` in `auto_pairing.py` calls both `sample_12` and `sample_13` `sample`.

| Pros | Cons |
| --- | --- |
| <ul><li>Uploaded workbooks for lists of pairs would get useful names</li></ul> | <ul><li>Sample sheets don't use it</li><li>Nothing is lost</li><li>Adds server code to a client branch</li></ul> |

<details><summary>Details</summary>

The first evaluation left open what happens to such a list. I followed it now:

- The server only makes a name if the workbook's column for it is empty. I ran the parser with `sample_12` and `sample_13`, and all four rows got the name `sample`.
- The rule builder gets these rows. It stops with "Duplicate identifiers detected, collection identifiers must be unique." I read this in `RuleCollectionBuilder.vue` and didn't run it.

So the user gets a message and can fill in the names. It's a real fault, and small enough for a row of its own in the findings triage. Pairs with the same file names in different folders need numbers there too, as in the sheet.

</details>
