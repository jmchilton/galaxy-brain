The one new browser test got a simpler check of the uploaded files; its selectors, waits and screenshots were already fine.

Run via Opus 5.6 at medium effort.

The changed test, `test_upload_activity_warns_about_pairs_that_do_not_match`, was **not run** after the change; the coordinator runs it.

## Changed

- **Check of the uploaded files:** a loop replaces the nested expression. It still compares the content and the kept name of each file, but the expected result lists each name once.
- **Text of the warning** is read with `wait_for_text()`.

## Not changed

- **Selectors:** the test uses only `navigation.yml` and the existing helpers. The warning already has its own `data-test-id`.
- **Waits:** there are no sleeps.
- **Screenshots:** it takes one with the warning and one after sorting.
- **No new helper:** only this test reads the files of a list of pairs.
- **No browser check for the text at each pair,** because the component test covers it.
- **The other tests in the file** belong to the merged branch or were there before.
