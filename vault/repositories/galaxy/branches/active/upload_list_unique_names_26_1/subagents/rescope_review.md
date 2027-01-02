Review after the scope was expanded. It found nothing that has to change, and none of its four optional points led to a change.

Run via Opus 5.6 at medium effort.

- **Names that are only cleaned up** (`s1/quant.sf` is stored as `quant.sf`) still aren't shown. That happens in every upload, not only in lists.
- **`processDirectBatch`** has no caller outside its tests. Removing it is a separate cleanup.
- **The fallback `pair_N`** can't be reached, but is older than the branch.
- **Merging to `dev`:** see the implementation debrief.

<details><summary>Review</summary>

Code reading at `56bdc70b071`, plus the client tests. Nothing has to change.

**Optional**

1. **Names that are cleaned up but not numbered aren't shown.** `CollectionCreationConfig.vue:76-89` lists only numbered files. A single `s1/quant.sf` is sent as `quant.sf`, and `Galaxy5-[x].bed` as `x`, while the form still shows the long name. It was like this before the branch. Only the numbered names can be called "shown before the upload".
2. **`processDirectBatch` doesn't set `keep_name`** (`useUploadBatchOperations.ts:146`). It would clean the names a second time, so `a?.sf` and `a?_1.sf` would both become `a`. Only a test calls it, here and on `dev`. Remove it in a separate change, or remember this if it gets a caller.
3. **`|| pair_N` in `getPairNames` can't be reached** (`collectionElements.ts:66`). `guessNameForPair` falls back to `<forward>_and_<reverse>`, which is never empty. The code was moved, not added.
4. **Merging to `dev` has conflicts** in `CollectionCreationConfig.vue`, its test file, and the browser tests, which have another file name there. `dev` also uses other form components, so the selectors in the unit tests need a check.

**Checked, no problem found**

- **Lists:** the preview and the upload both use `getListNames` on the same items. `keep_name` sends those names unchanged. Library datasets skip the cleanup in both places, and their collection is built from the numbered names.
- **Pairs:** the preview and both ways to build pairs use `getPairNames` on the same names in the same order. With an odd number of files the preview leaves out the last one, and the upload can't start.
- **All five methods** pass the same `uploads` to the preview and to `buildPreparedUpload`, and follow edits in the table.
- **Changed for pairs:** only the number that a repeated name gets when another pair already has that name. The elements are otherwise the same.
- **Uploads without a collection:** same items and names. `keep_name` is false and isn't part of the request.
- **Composite uploads** pass their own API items and no collection, so nothing changes for them.
- **Name that is empty after cleaning:** in a list it is now sent as `New File`. Before, the server chose a name. This is needed to keep the names different.

</details>
