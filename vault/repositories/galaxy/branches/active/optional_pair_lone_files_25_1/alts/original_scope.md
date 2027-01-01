# Original scope

`optional_pair_lone_files_25_1_alt_original_scope`, `1e3cd7b708f`, 6 commits on `release_25.1`.

It has the fix itself: a lone forward file becomes `unpaired`, samples that don't fit together are named before the click, and lists of pairs can be built from history datasets.

Compared with the branch:

- **Unknown indicators and repeated identifiers** are still reported after the click, on the error page.
- **Apply Rules** still loses a lone forward file if its result is a single `paired_or_unpaired` collection. This version changes only the client.

It was hardened in full. Its records are in [`earlier_drafts/1/`](../earlier_drafts/1/).
