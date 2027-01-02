Run via Opus 5.6 at medium effort.

# Test challenges debrief

Nothing to change. This covers all tests of the branch at `56bdc70b071`.

## Why each test stays

- **`upload.test.ts`, names in a list:** each row is a different rule, checked in the request that is sent. A browser test for each would be slow.
- **`upload.test.ts`, library datasets and uploads without a list:** they cover names that are not cleaned up, and uploads that must not change.
- **`upload.test.ts` and `collectionElements.test.ts`, pairs:** uploads and library datasets build pairs in different formats, so both have a test.
- **`CollectionCreationConfig.test.ts`:** mounts the real component without mocks. The names of pairs, library datasets and folders in names aren't in the browser test.
- **`PasteContentUpload.test.ts`:** checks whether the upload can start. Only the server is mocked.
- **Browser test:** the only one that shows that Galaxy stores all files with the right contents. It uses the existing helpers for the upload form and for reading a collection.

## Not added

- **A browser test for the names of pairs:** the form and the upload use one function, and unit tests check the result in both. A browser test already uploads a list of pairs.
- **A test that each upload method passes its items to the preview:** it would only repeat one line of each template.

## Checks

- 158 client tests of the upload form pass.
- With the changed source files from the baseline commit, 15 of the new or changed tests fail, each at its own assertion. The unchanged baseline tests pass.
- "Shows which files become a pair" was a baseline test. It now also checks the name, so it is one of the 15.
- The browser test wasn't run again, as it didn't change. Without the fix it would fail while waiting for the numbered name in the form.
