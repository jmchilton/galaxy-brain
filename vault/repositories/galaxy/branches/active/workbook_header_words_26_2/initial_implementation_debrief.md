# Initial implementation debrief

Galaxy now only reads a column of an import sheet if its header has one of Galaxy's names as whole words. `Urine`, `Genotype`, `Genome size` and `Patient name` are ignored. In a sample sheet, extra columns can't replace a sample's link or identifier anymore.

## The rule

- **Everyday words** (`name`, `type`, `genome`, `build`, `info`, `tag`, `extension`, and phrases such as `Genome build`) have to be the whole header.
- **Terms with one meaning** (`URL`, `MD5`, `list identifier`, `name tag`) can have other words before or after them.
- **Left out first:** a number at the end and "optional", and for the terms also "forward" and "reverse". `Forward tag` is a barcode, not a tag.
- **Word breaks** are also between letters and digits, before a capital, and between scripts, so `url1`, `fastqURL` and `文件URL` still work. Plurals count too.

## Choices

- **One list of names:** the accepted names are in `rule_targets.yml`, which the server and the client already share. Only the rule itself, about 20 lines, exists twice, in Python and TypeScript.
- **Kept although the sketch dropped them:** `Sample name`, `Dataset name` and `Genome assembly`, and also `Genome version`. None gives a result worse than today's. In a sample sheet, `Sample name` still replaces the identifier until `sample_sheet_unique_identifiers_25_1` is merged.
- **Newly read:** terms with a number or "forward" after them, such as `FASTQ URL 1`. Before, a sheet with only such links was refused. `URL deferred 1` and `Name Tag 1` now mean what they say.
- **Sample sheets:** extra columns can only be of the types that the help sheet offers. Links, identifiers and collection names are ignored, and so is a column that would replace a workflow's column of the same name, such as `dbkey`.

## Seen in the browser

| Sample sheet with an extra column | Before | Now |
| --- | --- | --- |
| `Download URL` | **Galaxy imports the other link**, and says that the collection was created | The sample's own file |
| `List Identifier` | Both samples are called `batch1` | `sample1` and `sample2` |
| `Genotype`, `Genome size` | The import stops | Ignored |

## Tests

- **Shared specification,** for Python and TypeScript: the 88 spellings and others that people use in a commit of their own, which passes before the change. Then 30 headers that must be ignored.
- **Python and TypeScript agree** on 60,000 random headers. Done once, not kept.
- **Unit:** 157 pass in the three files for workbooks. Two new tests for the sample sheet.
- **Playwright:** two new tests and the six for workbooks pass. Both new ones fail without the change.

## Review

The [review](subagents/initial_review.md) led to several changes, which are included above. The snapshot is from just before them.

## Snapshot

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/workbook_header_words_26_2/differential-review/snapshots/20270102T002022Z-implementation-c718efc047a4.json
  implementation @ c718efc047a4 vs origin/release_26.2 (merge-base 6452a70cad88)
  first snapshot: 4 commits, 11 files, 34 hunks
```
