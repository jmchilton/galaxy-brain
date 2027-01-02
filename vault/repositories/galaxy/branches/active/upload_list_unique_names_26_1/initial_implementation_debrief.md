# Initial implementation debrief

Files with the same name all end up in the list, with a number, and the form shows the new names before the upload starts. Base `release_26.1` at `95e65deeee1`, head `88fd3a3345f`, 3 commits, client only.

| Commit | What it does |
| --- | --- |
| Baseline tests | Pins down the collection settings of the form, which had no tests, and the numbers of repeated pairs |
| Leave pasted texts without content out | They were counted as files, although they are skipped. With three texts and an empty one, a list of pairs seemed fine and the third text was dropped |
| Keep all files of a list | `quant.sf` and `quant_1.sf`, a preview of the new names, and a browser test with the stored contents |

## Choices

- **The number goes before the extension,** as the name can decide the datatype: `reads_1.fq.gz`. The names of pairs have no extension.
- **Names that appear once never change,** also if a number would fit: with `a.sf`, `a.sf` and `a_1.sf`, the second becomes `a_2.sf`.
- **The names are decided in `buildPreparedUpload`,** not in `buildCollectionUploadPayload`. So the progress panel shows them, library datasets get them too, and 26.2, which reverses the list before it builds the payload, still numbers in the order of the form.
- **The compared name is the one that is sent.** The form cleans names up (folders, `%20`, `Galaxy5-[…]`), and cleaning a second time could make two names the same again.
- **Library datasets** with the same name made the collection fail with an error, after they were copied. They are numbered now. Their names aren't cleaned up, so they are compared as they are.

## Checks

157 client tests of the upload form and 3 Playwright tests pass, with CI's strict check. ESLint, prettier, black, isort and ruff pass.

```
created vault/repositories/galaxy/branches/active/upload_list_unique_names_26_1/differential-review/snapshots/20270101T233755Z-implementation-88fd3a3345f2.json
  implementation @ 88fd3a3345f2 vs origin/release_26.1 (merge-base 95e65deeee1c)
  first snapshot: 3 commits, 10 files, 27 hunks
```
