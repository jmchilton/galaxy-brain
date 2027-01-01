# Rescope debrief

The first [scope evaluation](earlier_drafts/1/scope_evaluation.md) recommended a small expansion, so that a checksum in a sheet is always checked against its own file, and a right one passes. The branch now has four more commits. The refusal is still the last one. The version before is the alternative [original scope](alts/original_scope.md).

| Added | Why |
| --- | --- |
| `b77a8ae2f33` from 26.2: fetch workbooks read columns from their own positions | With `URI,Notes,MD5`, the note was used as the checksum. Since blank cells are skipped, empty notes meant that nothing was checked |
| `6d91eaefbee` from 26.2: the same for sample sheets | Same bug in the other parser |
| `381cb084ddf` from 26.2: short text rows | The first pick makes such rows fail where they used to import with shifted cells |
| Uppercase checksums are accepted, and stored in lowercase | PowerShell writes them in capitals |

The first two picks are by mvdbeek, the third by John. Two tests differ from 26.2, because 25.1 lacks what the originals need.

**Not added:** SHA columns of sample sheets. 25.1 to 26.2 ignore them on the server. `collection_bad_checksum_25_1` has the fix (from #25489), and this branch has to follow that one anyway.

The [review](subagents/rescope_review.md) led to the third pick and to two corrections.
