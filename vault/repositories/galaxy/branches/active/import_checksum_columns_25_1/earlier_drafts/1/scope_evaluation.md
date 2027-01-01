**Recommendation: expand, by three small commits. Keep everything that is there, with the refusal still last.** Add: (1) `b77a8ae2f33` from 26.2, so that a column Galaxy doesn't know no longer shifts the checksums after it in rule-based import; (2) `6d91eaefbee` from 26.2, the same for sample sheets; (3) accept uppercase checksums, one line in `verify_hash` and a unit test. Don't add code for the SHA columns of sample sheets: `collection_bad_checksum_25_1`, which this branch has to follow anyway, already makes them work. Leave second `Tag` columns and empty second links out.

Run via opus at high effort.

Evaluated at `16583e41e08`. The three additions finish one sentence: a checksum in the sheet is checked, against its own file, and a right one passes. The proposal doesn't cover them, so they are John's to refuse. Each is its own commit and can be dropped.

## Possible Decompositions

About 85 added lines of code and 240 of tests, in 6 commits. In landing order:

| | Piece | Commits | Needs |
| --- | --- | --- | --- |
| 1 | Rule builder: SHA names, blank cells | `4c9b7fa744b`, `251ff44e19a`, `3990e45849c`, `85a06b957dd` | – |
| 2 | Sample sheet: the second checksum column | `1580a1dafbc` | 1, for the table of names |
| 3 | *If expanded:* unknown columns, two backports | `b77a8ae2f33`, `6d91eaefbee` | – |
| 4 | *If expanded:* uppercase checksums | new | – |
| 5 | Refuse one checksum for two files | `16583e41e08` | 1, so that blank cells are a way out; 3, to see the right cells |

- **One PR** with all of it, the refusal last.
- **Two PRs:** 1 to 4 as plain fixes, then 5 as a behavior change.
- **Backports apart:** 3 as a backport PR of its own, before the others.

## Overview

| Scope | Advice |
| --- | --- |
| As implemented | Keep |
| Unknown columns shift the cells after them | **Add**, two backports |
| Uppercase checksums | **Add**, one line |
| The refusal | **Keep** as the last commit |
| SHA columns of sample sheets | Don't add; state the dependency |
| Second columns of other kinds | Leave out, report |
| Empty optional second links | Leave out, another branch has it |
| Lone checksum column of a paired sample sheet | Leave out |

## As implemented

SHA columns work in rule-based import, blank cells are skipped, the second checksum column of a paired sample sheet is used, and one checksum for two files is refused.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes what the issue reports</li><li>Reviewed and tested as it is</li></ul> | <ul><li>**With an unknown column, skipping blank cells can hide a checksum that isn't used** (next section)</li><li>A right checksum in capitals still fails</li></ul> |

## Expand: read each column from its own position (recommended)

Both parsers drop a column with an unknown title, but still match the cells by position. So `Notes` before `MD5` puts the note in the checksum. 26.2 has a fix for each parser, both by mvdbeek: `b77a8ae2f33` (rule-based import) and `6d91eaefbee` (sample sheets).

| Pros | Cons |
| --- | --- |
| <ul><li>This branch makes one case worse: with `URI,Notes,MD5` and empty notes, the file used to fail its check, and now it isn't checked and nothing says so</li><li>The refusal reads the same shifted cells, so it misses such a sheet too</li><li>Already in 26.2 and `dev`, each with a test</li><li>Small: 15 and 11 added lines of code</li></ul> | <ul><li>Concerns every column, not only checksums</li><li>A few more conflicts when merging into 26.2</li></ul> |

<details><summary>Details</summary>

**Ran**, with the parsers of this branch and with both commits applied. Every checksum in the sheets is `abc`:

| Sheet | Now | With the backports |
| --- | --- | --- |
| `List Identifier,URI,Notes,MD5` | the checksum is `note` | `abc` |
| `Notes,List Identifier,URI,MD5` | the link is `a`, the checksum is the link | right |
| `List Identifier,URI 1,URI 2,Notes,MD5`, empty notes | both checksums blank, not refused | `abc` for both, so the refusal sees them |
| Sample sheet with `Notes,MD5,Tag,Tag 2` | the checksum is `note`, the first tag is `abc` | right |

The implementation review says 26.2 fixed this only for rule-based import. `6d91eaefbee` fixed sample sheets there as well.

**On this base:** `git cherry-pick -x` both, before the refusal. In trial merges, `b77a8ae2f33` applies cleanly. `6d91eaefbee` conflicts only in `test_sample_sheet_workbook.py`, where its test lands beside tests that 25.1 doesn't have. The refusal then conflicts in `parse`: keep the two lines with `column_indexes` and put `_validate_checksums_of_pairs(raw_rows, column_headers)` after them. Add one case with an unknown column to the refusal's test.

**Merging forward:** neither adds a conflict in 26.0 or 26.1, which get the fix this way. In 26.2 and `dev` the two parser files and their tests conflict, because later commits rewrote the same lines (`read_data_rows`). Keep theirs, and add only the call of the refusal. `workbooks.py` conflicts there without the backport too.

**Not included:** a text row that lacks its last cells still stops the import with an error, as on the base. 26.2 fixed that in `381cb084ddf`.

</details>

## Expand: accept uppercase checksums (recommended)

`verify_hash` compares the text exactly with a lowercase digest, so a right checksum in capitals fails. PowerShell's `Get-FileHash` writes them that way.

| Pros | Cons |
| --- | --- |
| <ul><li>A right checksum stops failing, which is what this issue is about</li><li>One line, and it covers imports, the API and deferred datasets</li><li>It matters more once SHA columns work</li></ul> | <ul><li>Touches a shared function on the server</li></ul> |

<details><summary>Details</summary>

**The change:** in `lib/galaxy/util/hash_util.py`, `if calculated_hash_value != hash_value.lower():`, and a unit test with a lowercase, an uppercase and a wrong checksum. `hexdigest` always returns lowercase, so nothing that passes today can fail.

Doing it in `verify_hash` is better than in the client, which has two places and wouldn't help API users. The dataset keeps the checksum as the user wrote it.

**Merging forward:** clean into 26.0, 26.1, 26.2 and `dev` in trial merges; none of them has a fix. `collection_bad_checksum_25_1` calls the function and doesn't change it.

**Ran:** `verify_hash` on this branch accepts a SHA-256 in lowercase and refuses the same one in uppercase.

</details>

## The refusal: keep it, as the last commit (recommended)

A sheet for rule-based import is refused if a row has two links and a checksum, but not two checksum columns of that kind.

| Pros | Cons |
| --- | --- |
| <ul><li>At most one of the files could pass, so almost no import that works is lost</li><li>The message comes before the import and says what to add</li><li>Blank cells and empty second links still pass</li></ul> | <ul><li>Changes behavior on a release branch</li><li>With deferred links, such a sheet imports today, and one file fails later</li><li>Needs a line by hand in `parse` from 26.2 on</li></ul> |

Dropping it leaves a wrong "failed" on one file of each pair. Splitting it off costs a second PR that depends on this one. Neither is worth it while the commit stands alone. If a reviewer objects, drop it; `HASH_COLUMN_TYPES` goes with it.

## SHA columns of sample sheets: don't add code

The grid sends `SHA-1`, `SHA-256` and `SHA-512` keys, which 25.1 to 26.2 accept and ignore. The user sees the checksums in the grid and nothing is checked.

| Pros of adding it here | Cons |
| --- | --- |
| <ul><li>The branch would do what its title says without the other one</li></ul> | <ul><li>`collection_bad_checksum_25_1` has the server fix already, and this branch has to merge with or after it</li><li>Alone it would do harm: until that branch is in, a wrong checksum in a collection gives an empty green dataset, and a sample sheet is always a collection</li></ul> |

**Instead:** say in the PR text and in `index.md` that SHA columns of sample sheets are checked once `collection_bad_checksum_25_1` is in. After both are merged, one import of a sample sheet with a wrong `SHA256` should fail.

<details><summary>Details</summary>

`create_fetch` in `services/tools.py` dumps the request by field name, so `SHA-256` becomes `SHA256`, and `replace_request_syntax_sugar` doesn't know that name. A script confirmed it for all three. `MD5` and a `hashes` list arrive intact.

There are two ways to fix it, if the other branch is dropped or loses that part:

| | Server, as in #25489 | Grid |
| --- | --- | --- |
| Change | `by_alias=True` in the `model_dump` of `create_fetch`, one line | Send a `hashes` list like the rule builder, about 3 lines in `attachExtraMetadata`, and changed tests |
| Also fixes | API users and landings that send SHA keys | Nothing else |
| On 26.0 to 26.2 | Merges cleanly | Conflicts in 26.2, in lines that conflict already |
| On `dev` | One conflict; keep `dev`'s line | Not needed there, but harmless: both forms end in the same list |
| Test | The two API tests of #25489 | A client test |

**Prefer the server.** It is the cause, and `dev` has the same line. In the other branch it is in `8c09e28eaf5`, with the API tests picked from #25489. Its current version and its "no collection landing edits" version have the fix; its "original scope" version doesn't.

The change that #25489 makes to `data_fetch.py` is about archives to unpack, which sheets don't use.

</details>

## Second columns of other kinds in a sample sheet: leave out

With two `Tag` columns, the grid now shows both, but only the first is sent. Before this branch it showed the first one twice.

| Pros of adding it | Cons |
| --- | --- |
| <ul><li>Few lines for tags, which `rule_targets.yml` allows several of</li><li>Editing the second column has no effect now, and the grid doesn't say so</li></ul> | <ul><li>Not about checksums</li><li>It is one part of a larger gap: `Group Tag` and `Name Tag` columns are ignored in sample sheets altogether, even a single one</li><li>A second `Genome`, `Type`, `Name` or `Info` has no clear meaning</li></ul> |

Worth a finding of its own, about all tag columns of sample sheets, in 25.1 to `dev`. The values now shown are the real ones, so the branch doesn't need to change for it.

<details><summary>Details</summary>

`attachExtraMetadata` has no case for `group_tags` or `name_tag` on this branch, 26.2 or `dev`, though the help sheet of the workbook lists both. The rule builder uses every `tags` and `group_tags` column and the first `name_tag`. A fix would collect all three in the grid the same way, about 10 lines. It merges into 26.0 and 26.1; the same function is indented differently in 26.2 and `dev`, so it conflicts there. Read in the code, not run.

</details>

## Empty optional second links: leave out

An empty "URI 2 (Optional/Reverse)" still becomes a second file with the link `http://`, and the server refuses the import.

| Pros of adding it | Cons |
| --- | --- |
| <ul><li>Galaxy's own workbook for optional pairs leads to it</li></ul> | <ul><li>`rule_builder_empty_identifiers_25_1` handles empty links in the rule builder</li><li>No checksum is involved</li></ul> |

This branch lets such sheets through as before. Sample sheets handle an empty optional second link already. No release has a fix for the rule builder.

## Lone checksum column of a paired sample sheet: leave out

It is used for the forward file, even if its title is `MD5 (Reverse)`. The refusal could cover it, or the title could be read.

| Pros of adding it | Cons |
| --- | --- |
| <ul><li>Both imports would treat such a sheet the same</li><li>A checksum titled "Reverse" would not fail the forward file</li></ul> | <ul><li>Refusing stops sample sheets that import today</li><li>Reading "Forward" and "Reverse" in titles is a new feature, and the link columns don't do it either</li></ul> |

The proposal decided this, and nothing found here changes it. It is the same in every release.

## What was checked

- **Ran:** the parsers, the request model and `verify_hash` with scripts, and trial merges into 26.0 to `dev` and with the two sibling branches. This branch merges cleanly with `collection_bad_checksum_25_1`, and conflicts with `rule_builder_empty_identifiers_25_1` only in `test_uploads.py`.
- **Only read:** the rest. No client test, server or browser was run, and no code was changed.
- **Merging forward as implemented:** `RuleCollectionBuilder.vue` conflicts from 26.0 on and `navigation.yml` in 26.1 and 26.2. From 26.2 on, so do `SampleSheetGrid.vue`, `HiddenWorkbookUploadInput.vue`, `workbooks.py` and `test_uploads.py`.
