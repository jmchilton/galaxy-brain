Run via Opus 5.6 at medium effort.

# Test challenges debrief

Small changes, all in tests, in one fixup commit for "Keep all files of a list". No test was added and no source code changed.

## Changed

- **Three tests passed without the fix.** They checked that separate datasets and lists of pairs keep repeated names. They are now part of the tests that check the numbers in a list, which fail without the fix.
- **Dropped the case of a name that is empty after cleaning.** It takes the same path as the default name, `New File`, which is still tested.
- **Dropped the unit check that a renamed file loses its number.** The browser test does this with a real rename.
- **The browser test uses `get_collection_element_contents`** instead of its own loop over the elements.

## Kept

- **The table of names in `upload.test.ts`:** each row is a different rule, checked in the payload that is sent. A browser test for each would be slow.
- **The preview tests in `CollectionCreationConfig.test.ts`:** they mount the real component without mocks. The one for library datasets covers names that the browser test doesn't.
- **`PasteContentUpload.test.ts`:** it covers whether the form can be started, with only the server mocked.
- **The browser test:** the only one that shows that all files are stored, with the right contents. One is enough.

## Not covered

No test checks that the library form passes `files-are-copied` to the preview. It is one fixed attribute, so a test didn't seem worth it.

## Checks

- With the source files of the baseline commit, the baseline tests passed. The other new client tests failed at their own assertions, except the three above. This ran before the changes; the checks that were moved come after assertions that failed in that run.
- After the changes: 153 client tests of the upload form pass, and so does the changed browser test with Playwright. ESLint, prettier, black and ruff pass.
