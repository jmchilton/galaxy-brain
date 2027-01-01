# Alt: original scope

Branch `sample_sheet_unique_identifiers_25_1_alt_original_scope`, 10 commits on `release_25.1`, head `3787a6ffd5d`.

It has the unique names, the check before importing, given names of pairs, and dropped sheets, and passed the whole first round of hardening. It lacks the two commits of the re-scope: automatic pairing can still join files of different samples, and a value in an open cell isn't imported. See the [re-scope debrief](../implementation_rescope_debrief.md).
