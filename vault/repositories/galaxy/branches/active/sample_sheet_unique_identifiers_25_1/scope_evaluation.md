Run via Claude Opus 5.6 at high effort.

# Scope evaluation, third round

**Recommendation: one small expansion. Name the rows of an uploaded sheet that have no identifier, as for pasted links.** It takes about ten lines and one test. Nothing else should go in, and nothing should come out.

This is a convenience and not a lost sample: today the form refuses such a sheet and says why. If John doesn't want another round, the branch is complete without it.

The [first](earlier_drafts/1/scope_evaluation.md) and [second](earlier_drafts/2/scope_evaluation.md) evaluations cover the other scopes, and I agree with their answers.

## Possible Decompositions

The branch adds 808 lines, 514 of them in tests, and removes 315. The [two ways to split it](earlier_drafts/2/scope_evaluation.md#possible-decompositions) from the second round still fit:

| Split | PRs, in order |
| --- | --- |
| By topic | 1. Automatic pairing, now with the commit for names that are nearly the same. 2. The sample sheet |
| In small steps | 1. Automatic pairing. 2. Pairs reach the sheet, and the two refactorings. 3. Names and the check. 4. Dropped sheets |

The expansion would go with the names.

## Recommended: name the unnamed rows of uploaded sheets

Give a row without an identifier a name from its file, whichever way the row got into the form.

| Pros | Cons |
| --- | --- |
| <ul><li>The same table works the same way, pasted or uploaded</li><li>With 50 unnamed rows, the user doesn't have to type 50 names</li><li>Uses the function that the branch already has</li></ul> | <ul><li>An identifier that was forgotten is filled in, and not pointed out. The user sees it in the sheet before importing</li><li>One more change to review and test</li></ul> |

<details><summary>Details</summary>

**Today:** an empty identifier in a pasted table gets a name such as `quant_2`. In an uploaded sheet it stays empty, and **Import** says `"Element identifier" is missing for ...`. The spreadsheet that Galaxy offers on the open sheet has the names filled in, so this mostly concerns sheets that someone filled in from the empty template or made by hand.

**What to add**

- **`sheet/identifiers.ts`:** a function that passes the links and identifiers of the parsed rows to `withAutoListIdentifiers`, and puts the names back.
- **`SampleSheetWizard.vue`:** use it where the parsed sheet becomes the rows. This covers dropped sheets too.
- **`SampleSheetIdentifiers.test.ts`:** one case, with an unnamed row, and a given name that must stay.

I tried the function in a scratch copy, outside the form:

| Identifiers in the sheet | Result |
| --- | --- |
| Two empty ones for `quant.sf`, and a given `quant` | `quant_2`, `quant_3`, `quant` |
| Empty ones for a pair and a single file | `a`, `c` |
| `x` twice | Unchanged, and still refused |
| A sheet for an existing collection, without links | Unchanged |

**Merging forward:** 26.2 also reads a pasted table with a header as an uploaded sheet. The function should be used there too, or an empty identifier in such a table stays empty.

</details>

## As implemented

Each row that Galaxy names gets its own name, a sheet with missing or repeated names isn't sent, and numbered samples are paired correctly.

| Pros | Cons |
| --- | --- |
| <ul><li>Solves the issue for sample sheets: no open finding is about a lost sample</li><li>Reviewed three times</li></ul> | <ul><li>Uploaded sheets with empty identifiers have to be completed by hand</li><li>Two kinds of wrong pairs remain, see below</li></ul> |

## Expand: improve automatic pairing again

Use the other files in the list to tell samples from reads when files are missing.

| Pros | Cons |
| --- | --- |
| <ul><li>`s_1_1` and `s_2_1` would no longer be a pair beside `s_3_1` and `s_3_2`</li></ul> | <ul><li>The rule I tried makes other names much worse</li><li>Needs missing files, and mostly samples 1 and 2</li><li>A third change to the rules for pairs</li></ul> |

**Leave it.** Each new rule now moves the mistakes to other names.

<details><summary>What I tried</summary>

I ran the pairing code of 25.1 and of this branch on 300 random lists for each kind of name.

**With no files missing,** numbered samples such as `s_12_1`, replicates, dates and Illumina names were all paired correctly by the branch. On 25.1, every list of 24 samples named like `s_12_1` had wrong pairs.

**With 10% of the files missing,** these lists had wrong pairs:

| Names (`#` is the read) | Samples | 25.1 | Branch |
| --- | --- | --- | --- |
| `s_1_#` | 24 | 300 of 300 | 12 |
| `s_1_#` | 3 | 144 | 2 |
| `reads_#_sample_1` | 24 | 22 | 12 |
| `reads_#_sample_1` | 3 | 0 | **63** |

- **The last row is worse than on 25.1.** It's the known case of [two numbered lanes after the read](earlier_drafts/2/codex_review.md), but it also happens with more samples if only 1 and 2 are complete. Nearly always a file is left over, so the form shows the pairing step before the sheet. The PR should mention it.
- **The [Codex review](codex_review.md) says that the names alone don't tell samples from reads.** The rest of the list sometimes does. I tried a rule that first looks for the read in the same place of all names, and uses only that place. It removed the wrong pairs for 24 samples in the table. But with a sample, read and lane number, such as `s_3_1_2`, the right pairs fell from 21 of 24 to none.

</details>

## Contract: take out the newest commit, or all of pairing

| Pros | Cons |
| --- | --- |
| <ul><li>Fewer changes for the forms that build lists of pairs</li><li>People with unusual custom filters, such as `^F1` for `F1003`, notice nothing</li></ul> | <ul><li>Files of different samples would be joined again, now under names that look fine</li></ul> |

**Keep both.** What was lost is rare, and files without a partner are visible. A wrong pair often isn't. The newest commit removes more code than it adds, and can still be dropped by itself.

## Smaller items from this round's reviews

| Item | | Why |
| --- | --- | --- |
| Links with the file name only in the query, and no extension | Out | Not paired automatically any more, but they can be pasted in two columns |
| Folders that start with the name of their file | Out | Very unusual |
| Custom filters in different places, or for the start of a number | Out | This is what keeps numbered samples apart |
| Rows that share a link in the message | Out | The message also shows the name |
| Columns after the identifier in a pasted table aren't used | Out | Old. Tables without a header have their own row in the findings triage |
