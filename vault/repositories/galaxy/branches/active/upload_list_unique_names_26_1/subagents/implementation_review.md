# Review of the implementation

I acted on all three findings that had to change, and on one of the optional ones.

Not acted on:

- **The preview doesn't say which row is numbered.** The table has no row numbers, and the rows come in the same order.
- **`CollectionCreationConfig.test.ts` also exists on `dev`.** It belongs in the merge-forward notes.

<details><summary>Review</summary>

Code reading only, before the tests were run.

**Must change**

1. **Two elements could still have one identifier.** The branch compared cleaned names, but the payload cleaned the new name again, and sent no name where the cleaned one was empty. `x%3F.txt` three times was sent as `x` twice. Fix: send exactly the name that was compared. *Done, with `keep_name` and tests.*
2. **Paste Content:** the preview got all texts, the upload only those with content, so the preview could announce a number that isn't used. Fix: one list for both. This also corrects the check for an even number of files in pairs. *Done, in its own commit.*
3. **The browser test** used links whose path was decoded as part of the content. *Done: it uploads local files.*

**Optional**

- Expect to port the tests when merging to `dev`, which has a test file with the same name.
- Say which row is renamed.
- Replace the double negative that finds library datasets. *Done.*

**No problem found:** all five methods, in the page and in the dialog, go through `buildPreparedUpload`. Retries only rebuild library collections, from names that are already numbered. `processDirectBatch` has no caller outside tests. The merge with 26.2 is clean and the names stay with their files. The payload of pairs is unchanged.

</details>
