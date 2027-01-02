No refactoring of the base branch was performed.

Run via Opus 5.6 at medium effort.

I looked at three parts that could have been a commit of their own.

- **`cleanFileName` and `getUploadName` in `client/src/utils/upload.ts`:** they come from one expression in `getListNames`. Taking them out is about ten lines, and the only reason is that pairs now use them too. The commit that names the pairs is short and shows that reason.
- **`buildMember` in `buildPairedElements`:** it only exists because both files of a pair now also send their file name.
- **`findPairProblem` and its messages:** these are new code, not moved code. The upload form uses them first and the builder for a single pair second, so the order of the commits is right.

The baseline tests for the API stay as the first commit.
