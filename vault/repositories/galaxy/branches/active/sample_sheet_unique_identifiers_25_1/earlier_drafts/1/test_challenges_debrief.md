Run via Claude Opus 5.6 at high effort.

# Test challenges debrief

**Status: not blocked.** No defect found, and the implementation is unchanged. The changes are in commit `9196dbcb435`. All 12 component tests pass, and so do all 4 browser tests of the file, run on a fresh build of the client. ESLint, prettier, black and ruff pass. `vue-tsc` was not run again.

## Component tests: 15 became 12

| Test | Decision |
| --- | --- |
| Names given in the table | Dropped. A browser test and "keeps given names" cover it |
| Files with the same name | Dropped. A browser test covers it, and the case with a later `quant_2` covers the counting |
| Names from files | Kept, without its check of the request. The browser tests check the stored files |
| `Name` column in an uploaded sheet | Moved to the browser. It used a made up answer of the server and a fake file |
| Pairs of custom filters | Kept. It also checks that **Back** returns to the pairing step, the one part of the commit from 26.1 that had no test here |
| Other names, numbers and messages | Kept. They are quick, and each would need its own browser run |

- **They go through the form, not through `identifiers.ts`.** Tests of its functions could not fail properly on the old code, and would be lost when the sheet changes in 26.2.
- **Only the grid library is replaced.** The sheet, the form and the pairing are the real ones.

## Browser tests: 2 became 3

- **New: `test_uploaded_sample_sheet_with_repeated_file_names`** uploads a real sheet in which two samples have the same `Name`, and checks that both are stored with their own content.
- **The two others** only share more of their setup now.
- **No longer tested:** the `Name` column with pairs. Single files and pairs use the same code for it.

## Do they fail without the fix?

On `release_25.1`, the 2 baseline tests pass and the 10 others fail, each at its own check. The new **Back** check fails if only that part of the commit from 26.1 is undone. The browser tests were judged by reading: the old code puts the `Name` in place of the identifier, so only one of the two samples would be stored.
