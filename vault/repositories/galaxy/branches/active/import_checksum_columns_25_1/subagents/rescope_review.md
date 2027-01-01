# Review of the expanded branch

Three of six findings led to changes. The others are reported only.

Fixed:

- **The refusal could trip over Galaxy's own workbook.** A generated workbook has instructions beside the data. In an added checksum column, a blank cell can hold one of them, such as "Instructions". The refusal now only counts cells that look like a checksum.
- **Short text rows.** Reading columns from their own positions left the missing cells out of a row, and the form then failed. 26.2's fix for that, `381cb084ddf`, is picked too.
- **Uppercase checksums were stored in capitals.** Galaxy compares stored ones as text. They are stored in lowercase now.

Not acted on:

- **Leftover instructions are still used as metadata** if the cell is blank, such as "Instructions" as the checksum or the genome. 25.1 does this already with two added columns. With an unknown column before them, it now takes one column less. 26.2 seems to do it too (read only).
- **Numbers in Excel cells** stop the import if the column is for text. `URI,Notes,Name` with a number as the name used to import with the note as the name. 26.2 reads them as text (`875d48d9842`).
- **A pair with one checksum column** is refused in rule-based import, while a sample sheet checks the forward file only. That is John's decision about the last commit.

<details><summary>Full review</summary>

Reviewed at `43e4a18e124`. The parsers of `release_25.1` and of the branch ran side by side on the same sheets.

Both picks have the same code as in 26.2, and nothing they call is missing on 25.1. One follow-up was (finding 2).

1. **Help cells can trigger the refusal** (run). A generated `list:paired` workbook with added `Notes` and `MD5` columns, MD5 blank, two or more rows: rows 3 and 4 read "Instructions" and "> 1." as the checksum. The old parser read the blank notes.
2. **Short text rows** (run). `URI,Notes,Genome` without the last cell: the old parser used the note as the genome. The branch left the key out, and `forBuilder` throws on that. Paired sheets raised a `KeyError`. Without an unknown column, both happen on 25.1 already.
3. **Numeric Excel cells** (run), see above.
4. **Uppercase checksums are accepted but stored in capitals** (run). `managers/datasets.py` would log a false warning, and `model/dereference.py` wouldn't match an existing dataset (read). All callers of `verify_hash` are safe. The check of tool tests in `tool_util/verify/interactor.py` has its own comparison and still needs lowercase.
5. **Sample sheets and rule-based import disagree** about one checksum column for a pair.
6. **Merging into 26.2 conflicts** in both parsers and their tests. In `parse`, the refusal should then take `text_rows`.

No change in behavior (run): sheets made from a collection, trailing blank headers, two MD5 columns with one blank, a blank MD5 in rows with two links. Now right: a blank header between columns, notes before the link, and values under `Notes,MD5`.

</details>
