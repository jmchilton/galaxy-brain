**Recommendation: expand, by two small commits. Drop nothing, and keep the refusal last.** Add: (1) `9fdae29bc0a` from 26.2, because without it many `.csv` and `.tsv` sheets with a checksum column and more than a few rows can't be read at all; (2) send every `Tag` column of a sample sheet, because since this branch the second one can be edited without effect. Don't pick the other delimiter commit (`a2428f1608e`) or the fixes for numeric cells. Leave the other points as they are.

Run via opus at high effort.

Second evaluation, at `f385d77d472`. The [first one](../1/scope_evaluation.md) led to the three picks and the uppercase checksums. Both additions were tried in a throwaway clone, where their tests passed.

## Possible Decompositions

About 125 added lines of code and 310 of tests, in 11 commits. In landing order:

| | Piece | Commits | Needs |
| --- | --- | --- | --- |
| 1 | Rule builder: SHA names, blank cells | `2ee27928a69`, `c713abb7a93`, `c58f85e8964`, `d30f9971254` | – |
| 2 | Sample sheet: second checksum column (*if expanded:* and tag columns) | `51367008940` | 1, for the table of names |
| 3 | Backports from 26.2 (*if expanded:* and `9fdae29bc0a`) | `c6d2670d394`, `916b4a81d87`, `8ca0590c9da` | – |
| 4 | Uppercase checksums | `26b7a7674d2` | – |
| 5 | Refuse one checksum for two files | `869ab7930d7`, `f385d77d472` | 1, so that blank cells are a way out; 3, to see the right cells |

- **One PR** with all of it, the refusal last.
- **Two PRs:** 1 to 4 as plain fixes, then 5 as a behavior change.
- **Backports apart:** 3 as a backport PR, then the rest.

## Overview

| Scope | Advice |
| --- | --- |
| As implemented | Keep all of it |
| Text sheets with long rows | **Add** `9fdae29bc0a` |
| Second `Tag` column of a sample sheet | **Add**, about 3 lines |
| Second `Genome`, `Type`, `Name` or `Info` column | Leave |
| The refusal | **Keep** as the last commit |
| The three picks | Keep |
| Other delimiter commit, numeric cells | Leave out |
| Leftover instructions in blank cells | Leave out, fix on 26.2 |
| Empty heading in Excel | Leave out, report |
| Text that is no checksum | Leave |
| Uppercase checksums of workflow inputs | Leave out |

## As implemented

Each checksum is read from its own column, sent under the right name, and compared with its own file. Blank cells are skipped, and one checksum for two files is refused.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes what the issue reports</li><li>Each part is its own commit and can be dropped</li></ul> | <ul><li>**Many longer text sheets with checksums still don't import** (next section)</li><li>A second `Tag` column can be edited without effect</li></ul> |

## Expand: read text sheets with long rows (recommended)

25.1 guesses the delimiter from the first 1024 characters, which usually end in the middle of a row. Checksums make rows long, so the guess often fails. `9fdae29bc0a` by mvdbeek uses whole rows.

| Pros | Cons |
| --- | --- |
| <ul><li>Without it, the main case of this issue works reliably only for short or Excel sheets</li><li>It hits the sheets this branch asks for: two links and two checksums fail most</li><li>Already in 26.2 and `dev`, with tests</li><li>About 25 added lines in one function</li></ul> | <ul><li>Concerns every text sheet, also those without checksums</li><li>One more file conflicts when merging into 26.2</li></ul> |

<details><summary>Details</summary>

**Ran**, with the parser of this branch. Each number is the share of sheets that can't be read, from 300 made-up sheets with 20 rows and links of random length:

| Sheet | No checksum | MD5 | SHA256 | SHA512 |
| --- | --- | --- | --- | --- |
| One link, `.csv` | 0% | 29% | 48% | 30% |
| Two links, `.csv` | 35% | 81% | 82% | 70% |

Tabs give about the same numbers, and so does `release_25.1`. With the pick, every number is 0%.

Accession lists are likely worse, because their rows are all about the same length. With made-up links like `https://ftp.sra.ebi.ac.uk/vol1/fastq/…`, every sheet with 20 rows and an `MD5` or `SHA256` column failed, and so did every sheet with five pairs and any checksum. Most stop with "Could not determine delimiter" or "Failed to find any URI". Some tab-separated ones are split at a letter, and the parser returns broken links without a message.

**On this base:** `git cherry-pick -x 9fdae29bc0a` between `916b4a81d87` and `8ca0590c9da`. The only conflict is in `test_sample_sheet_workbook.py`, where two tests were added at the same place: keep both. The later commits apply cleanly, and the parser tests pass.

**Then** `8ca0590c9da` can have its test of paired sheets back. It was left out because of this delimiter problem. Its two cases without a blank line pass with the pick. Change the note in the commit message too.

**Merging forward:** nothing new in 26.0 and 26.1, which get the fix this way. In 26.2 and `dev`, `workbook_util.py` conflicts as well: keep theirs.

</details>

## Expand: send every `Tag` column of a sample sheet (recommended)

Before this branch, both `Tag` columns showed the first one's cells, and an edit in either was sent. Now each shows its own cells, and only the first is sent.

| Pros | Cons |
| --- | --- |
| <ul><li>Cells that the branch made visible and editable get an effect</li><li>`rule_targets.yml` allows several tag columns, and rule-based import sends them all</li><li>About 3 lines and a test</li></ul> | <ul><li>Not about checksums</li><li>`Group Tag` and `Name Tag` columns are still ignored in sample sheets</li></ul> |

<details><summary>Details</summary>

**On this base:** in `attachExtraMetadata`, read the cell with `columnToRowKey(extraColumn)` and add its tags to `urlElement.tags` instead of replacing them. Put it in a commit after `51367008940`. With this change, the checksum tests and a new one with two tag columns passed in Jest.

**Merging forward:** nothing new in 26.0 and 26.1. In 26.2 and `dev` the same function conflicts already.

**Showing only checksum columns their own cells** would bring back the old display, in which `Genome 2` shows the first genome and an edit there overwrites it. That is worse than a column that isn't used.

**Second `Genome`, `Type`, `Name` and `Info` columns** stay as they are. A file can have only one of each, and rule-based import also uses the first.

**`Group Tag` and `Name Tag`** are ignored in sample sheets even as single columns, in every release. That is a missing feature with an issue of its own.

</details>

## The refusal: keep it, as the last commit

A sheet for rule-based import is refused if a row has two links and a checksum, but not two checksum columns of that kind.

| Pros | Cons |
| --- | --- |
| <ul><li>At most one of the two files could pass</li><li>The message comes before the import and says what to add</li><li>It only adds lines, so it is easy to drop</li></ul> | <ul><li>Changes behavior on a release branch</li><li>With deferred links, such a sheet imports today, and one file fails later</li><li>Has to be placed by hand in `parse` from 26.2 on</li></ul> |

Nothing has changed since the first evaluation. A PR of its own would depend on this one and gain nothing. If a reviewer objects, drop the commit.

## The three picks: keep them, and add no others

All three are needed for the right checksum to reach the right file. With `9fdae29bc0a` there are four. These stay out:

| Left out | Why |
| --- | --- |
| `a2428f1608e`: only tab, comma and semicolon as delimiters | Sheets separated by spaces or `\|` import on 25.1, and this would stop them. Checksums don't need it: the 0% above are without it |
| `875d48d9842` and what followed: numbers in Excel cells read as text | Not about checksums, and about ten commits built on a reader that 25.1 doesn't have. It deserves a backport of its own, because a numeric sample name stops the import on 25.1 |
| `383fc366965`: blank rows | Changes which rows are imported and refuses others |

## Leftover instructions in blank cells: leave out, fix on 26.2

Generated workbooks have instructions beside the data, under the second added column. If a checksum there is blank, "Instructions" or "> 1." is sent in its place.

| Pros of adding it | Cons |
| --- | --- |
| <ul><li>In a workbook for pairs, the second checksum column is the one that the refusal asks for</li><li>The refusal wouldn't need its own test for text that is no checksum</li></ul> | <ul><li>About 50 lines in both parsers, half of them copies of code in 26.2</li><li>The file failed before too, and the message shows the wrong text</li><li>Only sheets with some checksums missing are affected</li></ul> |

<details><summary>Details</summary>

**Ran:** in generated workbooks for lists, pairs and sample sheets, blank cells in the second added column read "Instructions", "> 1.", "> 2." and "> 3.", on the base and on this branch. Other columns, such as the genome, have the same problem.

**On 26.2** the list of these texts exists (`_all_instruction_texts`), but only decides which rows are blank. There, treating such a cell as empty is a few lines for fetch workbooks and a few more for sample sheets, for all added columns. On 2026-12-28 John chose to recognize the texts and not to move the instructions, so this would follow that decision. It is worth a finding.

**If it is wanted here:** copy `instruction_texts`, `_help_configuration` and `_all_instruction_texts` from 26.2, and make such cells `None` in `_load_row_data`. I tried the part for fetch workbooks, without the sample sheets: its tests pass, and the refusal gets simpler. In 26.2 it conflicts in both parsers, which conflict already.

</details>

## Empty heading in Excel: leave out, report

The headings are read up to the first empty one, so an `MD5` column after a spacer isn't read. In a text sheet it is.

| Pros of adding it | Cons |
| --- | --- |
| <ul><li>About 5 lines</li><li>Excel and text sheets would be read alike</li></ul> | <ul><li>Notes to the right of the data would become columns. Another `URL` there can stop an import that works today</li><li>A column there can sit on the instructions of a generated workbook</li><li>Every release does the same, and the branch doesn't change it</li></ul> |

The user can see it: the column is missing in the rule builder and in the grid. The instructions themselves start in row 3, so they never appear as headings.

## Text that is no checksum: leave

A typing error is sent, and that file fails with a message that shows the text. Refusing the whole sheet for one bad cell would be worse, and skipping it would leave a file unchecked without a message. In a collection this needs `collection_bad_checksum_25_1`, like every wrong checksum. Nothing to do on this base or when merging forward.

## Uppercase checksums of workflow inputs: leave out

`dereference.py` stores the checksum of a workflow's URL input as it was written.

| Pros of adding it | Cons |
| --- | --- |
| <ul><li>One `.lower()`, and the same line is in every release up to `dev`</li><li>Galaxy could then find a file it already has</li></ul> | <ul><li>Not an import sheet</li><li>Nothing fails: `verify_hash` ignores case since this branch. At worst, a file is downloaded again</li><li>Needs a test of its own in the workflow code</li></ul> |

## Left to other branches

Failed checksums in collections and the SHA keys of sample sheets (`collection_bad_checksum_25_1`), rows without identifiers or links (`rule_builder_empty_identifiers_25_1`), and how failures are reported (`fetch_import_failures_26_2`).

## What was checked

- **Ran:** the parsers of `release_25.1`, of this branch and with the picks; the parser tests and the grid's checksum tests with the additions; and trial merges into 26.0 to `dev`, `collection_bad_checksum_25_1` and `rule_builder_empty_identifiers_25_1`. The additions bring one new conflict, in `workbook_util.py` from 26.2 on.
- **Only read:** workflow inputs, second columns of other kinds, and the code of 26.2. No server or browser was run, and no code on the branch was changed.
