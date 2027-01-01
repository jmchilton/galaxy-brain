Run via gpt-6.2-sol at high effort.

# Codex review

Two findings. One is fixed, the other needed only a clearer comment.

- **Fixed: several collection name columns.** Such rules can only be written by hand. The request uses the first column, but the new check used all of them, so it could miss a file's partner.
- **Not changed: a sample with two reverse files and no forward file** gets the message about the missing forward file, and not the one about repeated identifiers. Codex called this serious. The message is right, comes before the click, and its advice fits. If a forward file is there too, the old message about repeated identifiers still appears after the click.

Codex read the diff and the files around it. Its sandbox doesn't start on this machine, so it ran nothing. It reviewed the branch before the tests were reworked.

<details><summary>Findings as written by Codex</summary>

1. **P1, validation, `pairedFiles.ts:58`: Repeated reverse indicators are reported as a missing forward file.** The matcher collapses repeated indicators into a set and skips only samples with unknown indicators. Repeated reverse indicators therefore trigger the missing-forward warning, which disables the button and prevents the existing submit-time duplicate error from appearing.
2. **P2, reuse, `RuleCollectionBuilder.vue:1198`: Pair validation and request building use different collection-name keys.** The new validation groups rows by every column in the collection-name mapping. `buildRequestElements` uses only `collectionNameMap.columns[0]`. The editable rule source accepts a mapping with multiple columns, so the separate grouping logic can reject a pair that belongs to one collection.

</details>
