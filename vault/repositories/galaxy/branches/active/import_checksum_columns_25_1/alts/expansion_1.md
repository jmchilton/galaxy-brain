# Alternative: first expansion

Branch [`import_checksum_columns_25_1_alt_expansion_1`](https://github.com/jmchilton/galaxy/tree/import_checksum_columns_25_1_alt_expansion_1), head `f385d77d472`, 11 commits.

It has the [original scope](original_scope.md), the three commits from 26.2 that read columns from their own positions and fill short rows, and uppercase checksums. The [first rescope debrief](../implementation_rescope_debrief.md) says why.

Two cases go wrong there that the branch fixes:

- **Many longer text sheets with checksums can't be read.** With two links and two checksums per row, about 80% of made-up sheets with 20 rows failed, most with "Could not determine delimiter".
- **Only the first `Tag` column of a sample sheet is used.** The grid shows the others and lets you edit them, without effect.
