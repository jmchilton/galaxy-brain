# Debrief: workbook headers that are read as something else

## Result

Findings 3 and 26 are right, and they are one problem: the same function gives both headers a meaning they don't have. The fix needs two rules, though. The one suggested in finding 26, a number or the end of a word after "uri" and "url", does nothing for `Sample type`.

| Claim | Result | How |
| --- | --- | --- |
| `Urine` is read as a link and makes pairs | ✅ on 25.1, 26.2 and `dev` | [Script](reproduce.py) with both parsers. Seen in the browser on 26.2.rc1, as far as the table |
| `Sample type` and `Genotype` are read as the file type | ✅ on the same versions | The same script. The JavaScript error was seen in the browser on 26.2.rc1 |
| Numbers under `Uric acid` stop the upload with an error 500 | Half: in 25.1 to 26.1 and in the guide's 26.2.rc1. On today's 26.2 and `dev` (#25540), the number becomes a link | Script |
| A file type or link that Galaxy doesn't know ends in the JavaScript error | ✅ the server refuses it with a clear message, which the client drops | The server's check of the request, with a script |
| An empty `Urine` column left of the links gives no rows and no message | Only in 25.1 to 26.1. 26.2 and `dev` stop with a message that names `Urine` (#25538) | Script, and reading |

New, not in the findings:

- **Sample sheets are hit harder than rule-based import.** An extra column that is read as a link replaces the sample's own link. With a column `Download URL` beside the real one, Galaxy imports the wrong file without a message. This needs its own small fix in the sample sheet parser, because `Download URL` really is a link.
- **`Patient name` in a sample sheet loses samples** without a message: the name replaces the identifier, so of two samples from one patient only the last is kept. In a sheet of pairs, every pair is empty. A plain `Name` column does the same.
- **`Genome size` sets the genome build**, without a message.
- **Datasets instead of a collection:** `Urine` stops the upload with an error 500.
- **The workflow editor** objects to sample sheet columns called `Genotype` or `Cell type`.
- **Headers meant for Galaxy are misread too:** `URL deferred 1` is downloaded at once, and `Name Tag 1` is a name.

So data can end up wrong without a message: wrong build, wrong dataset names, and in sample sheets a wrong file or identifier. With `Urine` and `Genotype` the import fails instead.

The effects in sample sheets come from scripts on 26.2 and `dev`: the parser, the client's own functions, the server's check of the request, and the building of the collection. None of it was seen in the browser, and the scripts beyond [`reproduce.py`](reproduce.py) weren't kept.

## One issue

The matcher and the sample sheet parser's second link belong to one branch: both are about what an extra column may be taken for, and each fix is small.

## Duplicates

None. Searched issues and PRs, open and closed, for workbook header, workbook column, sample sheet header, sample sheet columns, rule based import workbook and `column_title_to_target_type`, and the galaxy-brain records.

## Other branches

None of them changes how headers are matched, and none touches `rule_target_columns.py` or its specification.

- **[`import_checksum_columns_25_1`](../../../branches/active/import_checksum_columns_25_1/index.md)** groups the checksum columns after they were matched. It also brings the fix for shifted cells to 25.1 (`0e52ec6a9cc`, `47235871cf5`, from #25257). **A fix for 25.1 to 26.1 must build on it:** without it, a column that Galaxy now ignores would push its cells into the next column. The script shows this on 25.1 with `Notes` before `Genome`.
- **[`sample_sheet_unique_identifiers_25_1`](../../../branches/active/sample_sheet_unique_identifiers_25_1/index.md)** already ignores a name column in sample sheets, so `Patient name` and `Name` no longer lose samples there. **Leave that part to it.** The rest of this issue remains.
- **[`fetch_import_failures_26_2`](../../../branches/active/fetch_import_failures_26_2/index.md)** shows the server's reason instead of the JavaScript error, so a `File type` that Galaxy doesn't know needs no work here.
- **[`rule_builder_metadata_url_25_1`](../../../branches/active/rule_builder_metadata_url_25_1/index.md)** changes `rule_targets.yml` and `rule_target_models.py`, in other lines.

## Oldest release

25.1, where both imports are new. I suggest `release_26.2` as the base: ignored columns are handled there, and the change can stop a sheet that works today. For 25.1, build on `import_checksum_columns_25_1`.

## Choices for the implementer

- **`Sample name` in an import of datasets:** it names the datasets today, which is often what people want. The proposed rule drops it together with `Patient name` and `Strain name`. Keeping it means one more name on the list.
- **Other spellings that stop working:** `Dataset name`, `Genome assembly`. [`header_spellings.md`](header_spellings.md) has what must be kept and what people may use. [`compare_rules.py`](compare_rules.py) tries the proposed rule on all of it: the 88 to keep are read as today.
- **Say what was ignored:** the server returns how each column was read (`parse_log`), and the client never shows it. Once more columns are ignored, a line about them would help. It can be a follow-up.
- **Two copies of the rule,** in Python and TypeScript. Only the workflow editor uses the second. Change both, and add headers that must not match to the shared specification.
- **`Paired Indicator`,** Galaxy's own label, isn't read today. Adding it is a small extra.

## Review

A fresh subagent checked the proposal against the code and the cited PRs, and ran the client's and the server's code on the parsed sheets. It found no duplicate. It added the lost samples and what the server refuses, found that Galaxy's own label `General Purpose Tag` would have been dropped by the sketch, and softened the claim about 25.1 to 26.1.

It suggested to lead with the lost samples, or to give them their own issue. I left the title, because the branch for repeated identifiers already fixes them.
