# Codex review

Run via gpt-6.2-sol at high effort, on the branch after the second expansion. Codex couldn't run commands here. It got the diff and the files around it.

One of five findings led to a change: the server splits tags at semicolons too, so `treated;day1` in a `Group Tag` column lost the prefix of the second tag. The grid now splits at both characters.

Not done:

- **A `Name` column replaces `forward` and `reverse` in a sample sheet of pairs.** True, and it was so before. `sample_sheet_unique_identifiers_25_1` fixes name columns in sample sheets. This branch now also reads the plurals `Sample names` and `Dataset names`, which has the same effect until that one is merged.
- **`Hash MD5 Sum for read 1`** is no longer read as a checksum, because words follow. The alert names the column. Nobody is likely to write it.
- **A deferred link next to an ordinary one** gives both files of the pair the setting of the first. This was so before.
- **Two links and a `Paired Identifier`** but no list identifier take two corrections, one message after the other. Each message is right.

Earlier rounds: [original scope](earlier_drafts/1/codex_review.md), [first expansion](earlier_drafts/2/codex_review.md).

<details><summary>The full review</summary>

### An extra dataset name can replace both read identifiers in a sample-sheet pair (P1, correctness)

`client/src/components/Collections/sheet/SampleSheetGrid.vue:312`

The parser allows the `name` metadata target. `attachExtraMetadata` then assigns its value to `urlElement.name`, the same field that carries `forward` and `reverse`. Fetch uses that field as the collection element identifier, and the paired collection builder only emits children under those two identifiers.

**Failure:** Import a paired sample sheet with two valid read URLs for `sample1` and an extra `Dataset Names` column containing `tumor`. The new matcher recognizes that header. Both child elements are sent as `tumor`, so the resulting pair lacks its forward and reverse children.

### Qualifying a recognized checksum header can silently disable verification (P1, correctness)

`lib/galaxy/model/dataset_collections/rule_targets.yml:127`

The alias table registers `md5`, `md5 hash`, and `md5 sum`. A standalone `Hash MD5 Sum` matches through the `MD5 Sum` suffix. Once a qualifier follows the full phrase, neither edge resolves. The previous matcher accepted these headers through its `hashmd5sum` prefix.

**Failure:** Import a workbook with `URI`, `Name`, and `Hash MD5 Sum for read 1`. Galaxy reports the checksum column as ignored and imports the file without verifying the checksum supplied in that column.

### Mixed URL columns give both files the first column’s download policy (P1, correctness)

`lib/galaxy/model/dataset_collections/rule_targets.yml:177`

The new aliases recognize qualified deferred URL headers. `_split_paired_data_if_needed` then stores both URLs under the first URL column’s key and removes the second column. The rule builder applies the surviving mapping’s deferred flag to both rows.

**Failure:** Import a workbook with `FASTQ Deferred URL`, `URI 2`, and `List Identifier`. Galaxy defers both reads, including the second read whose header requests an ordinary download. Reversing the URL column order makes both reads download immediately.

### Semicolon-separated Group Tags lose their group prefix after the first tag (P2, reuse)

`client/src/components/Collections/sheet/SampleSheetGrid.vue:314`

The grid splits only on commas before adding `group:`. Galaxy’s existing tag parser splits on both commas and semicolons when it applies the payload. Tag-column formatting needs a shared implementation that follows those separators across sample-sheet and rule-based imports.

**Failure:** Upload a sample sheet whose Group Tag cell contains `treated;day:1`. Galaxy persists `group:treated` and the ordinary tag `day:1`. The second tag is unavailable as `group:day:1`.

### The recovery advice can leave the workbook in the same rejected state (P2, validation)

`lib/galaxy/tools/fetch/workbooks.py:282`

When two URL columns exist, collection inference lists only those columns in `from_columns`, even if a `Paired Identifier` is present. The new validation bases its instructions on that incomplete list.

**Failure:** Upload a workbook with `URI 1`, `URI 2`, and `Paired Identifier`, and no list identifier. Follow the error’s advice to keep only one URL column. The remaining `Paired Identifier` still makes Galaxy reject the workbook for describing pairs without a list identifier.

</details>
