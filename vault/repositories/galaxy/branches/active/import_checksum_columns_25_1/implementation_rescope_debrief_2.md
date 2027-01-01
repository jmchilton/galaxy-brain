# Second rescope debrief

The second [scope evaluation](earlier_drafts/2/scope_evaluation.md) recommended two small additions. This is the second and last expansion. The version before is the alternative [first expansion](alts/expansion_1.md).

| Added | Why |
| --- | --- |
| `9fdae29bc0a` from 26.2, by mvdbeek: guess the delimiter of a text sheet from whole rows | Checksums make rows long, and 25.1 guesses from the first 1024 characters, which usually end inside a row. Many sheets with checksums and more than a few rows couldn't be read |
| Every `Tag` column of a sample sheet is sent | The branch shows each column's own cells, but only the first was sent, so an edit in another had no effect |

With the delimiter fixed, the commit picked from `381cb084ddf` got back its test of short rows in a sheet of pairs. Its cases with a blank line stay out, because 25.1 stops reading there.

`SampleSheetGridChecksums.test.ts` is now `SampleSheetGridMetadata.test.ts`, because it also covers tags.

The [review](subagents/rescope_review_2.md) led to two more commits: a number in a `Tag` cell no longer stops the import, and guessing the delimiter looks at 8,192 characters of a line at most.

These came after the branch was pushed, so they follow the commit with the refusal. It can still be dropped alone.

Checked at `8aa31ac96fb`: 94 Python and 9 client tests, types, lint and formatting pass.
