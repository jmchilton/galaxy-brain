# Debrief: checksum columns in imports

## Result

Finding 30 is right, also about SHA512. The claim from finding 32 is half right. Checked on 2027-01-01, without a server:

| Claim | Result | How |
| --- | --- | --- |
| SHA1 and SHA256 columns stop a rule-based import | ✅ on 25.1 and `dev` | The client sends `SHA1` and `SHA256` ([client test](reproduce_rule_builder.test.js)), and the API's model refuses both ([script](reproduce_server.py)). The guide's run saw it in the browser on 26.2.rc1 |
| A SHA512 column is ignored | ✅ on 25.1 and `dev` | The same client test: the request has no checksum |
| Two links can't each have a checksum: rule-based import | ❌ they can, with two columns of the same kind | The same script. Galaxy also tests it, with `fetch_workbook_paired_with_hashes.xlsx` |
| The same in a paired sample sheet | ✅ two columns are read, but both files get the first one | The parser with the script on 25.1 and `dev`, the request with a [changed unit test](reproduce_sample_sheet.patch) on `dev` |
| One checksum column beside two links is used for both files | ✅ in rule-based import. A sample sheet uses it for the forward file only | The script, and reading |

26.0, 26.1 and 26.2 have the same lines (read). A trial fix of the three names and of the sample sheet's second column passed the client tests on `dev`.

## One issue

All three claims are about checksum columns of a sheet, each has a fix of a few lines, and they fit one small branch. SHA512 is on the line below SHA256, so it can't be apart from finding 30. If it should be split, the sample sheet's second column is the part to take out: it has its own file and also concerns MD5.

## Duplicates

None. Searched issues and PRs, open and closed, for SHA256, SHA-256, `hash_sha`, checksum, workbook and rule builder hashes, and the galaxy-brain records.

- [#20288](https://github.com/galaxyproject/galaxy/pull/20288) added the columns to rule-based import, with the wrong names, in 25.1. [#19305](https://github.com/galaxyproject/galaxy/pull/19305) did so for sample sheets, in the same release.
- [#25489](https://github.com/galaxyproject/galaxy/pull/25489) (`dev`) made the server use the `SHA-*` keys of a file, which sample sheets send. It doesn't touch the rule builder.

## Other branches

None of them covers this.

- **`rule_builder_empty_identifiers_25_1`** changes `RuleCollectionBuilder.vue` and leaves `hash_sha515` out on purpose. A trial merge of the corrected names has no conflict.
- **`fetch_import_failures_26_2`** changes `RuleCollectionBuilder.vue` and `SampleSheetGrid.vue`, and leaves the sample sheet's second column out on purpose. Trial merges of both corrections have no conflict. It shows the server's reason instead of the JavaScript error, so the message needs no work here.
- **`collection_bad_checksum_25_1`** changes neither file. The order matters, though: in 25.1 to 26.2 a file that fails its checksum in a collection becomes an empty, green file ([record](../collection_bad_checksum_not_failed/index.md)). Once SHA columns work, a wrong SHA checksum ends that way too, instead of stopping the import. So this fix should land with or after that one.

## Oldest release

25.1, where the columns are new. A fix from there merges into 26.2 and `dev` without conflict in `RuleCollectionBuilder.vue`. `SampleSheetGrid.vue` was rewritten in 26.2 (#24050), so there the merge from 26.1 has two small conflicts.

## Choices for the implementer

- **One checksum column beside two links:** refuse the sheet (proposed), or check the forward file only, as sample sheets do. Refusing should not extend to sample sheets in a release, because such sheets import today.
- **SHA columns of sample sheets in 25.1 to 26.2:** the server ignores the keys they send until #25489 or a part of it is there. The grid could send a `hashes` list instead, as the rule builder does, and share its list of names.
- **Blank checksum cells:** the rule builder sends `""`, which can't match. The proposal skips them, as sample sheets do, because a sheet with checksums for the forward files only couldn't be written otherwise once a single column is refused. The branch for empty identifiers left this out, because skipping leaves a file unchecked without a message.
- **The refusal** changes behavior, so it can be a separate PR.

## Review

A fresh subagent checked the proposal against the code and the cited PRs, and reran the scripts. It found no duplicate and no wrong premise, and agreed on one issue. It added blank cells and the PR that brought the sample sheet's columns (#19305), and corrected the row about a single column in sample sheets, where even `MD5 (Reverse)` is used for the forward file. The blank cells were run with temporary scripts that aren't kept here.
