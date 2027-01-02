Run via Claude Opus 5.6 at medium effort.

- [x] What does the user see when it fails? A red message in the form, on the upload progress page, or on the collection in the history; only a dropped connection shows no message.

  <details>

  Read from the code, not run. This branch changes none of these messages.

  - **The list can't start:** "Start" is disabled, with a red message: "Collection name is required", "List requires at least 1 file", "List of pairs requires at least 2 files" or "List of pairs requires an even number of files". With an odd number of files, the preview also says "Last file will be skipped", although the upload can't start. That text is older than this branch.
  - **An empty local file:** the form lets it start. The progress page then shows "File data is empty for upload item: ..." on the list, and nothing is uploaded.
  - **Galaxy refuses the request:** the list is marked "Error" on the progress page, with Galaxy's message. Each file shows it too.
  - **The connection drops while a local file is sent:** no message. The form tries again every 10 seconds, and the progress bar stands still. Only a refusal for missing permission is shown as an error.
  - **A file can't be fetched:** the progress page already says "Collection created", because it only waits until Galaxy accepts the request. Later the whole collection fails in the history. Opening it shows "Failed to fetch collection element(s):" and the reason for each file.
  - **A library dataset can't be copied:** the message is on the list, on that dataset and on those after it. Datasets copied before it stay in the history.
  - **The library datasets are copied, but the collection can't be made:** Galaxy's message is on the list, and each dataset says "Uploaded successfully, but collection creation failed".

  For every error on a list, the progress page adds "You can try to manually create the collection from your history." That doesn't help if nothing was uploaded. There is no button to try again.

  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, they check the names in the request, the text in the form, and whether the upload can start.
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, `42bc8dada55` has only tests and comes first.

  <details>

  The refactorings `e183239cdf2` and `f0cd680a679` come before the changes that build on them. Each later change of names, and the fix for empty texts, has its tests in the same commit. `8daf3d6e5ae` changes one baseline test on purpose, because the preview of pairs now shows names. Read from the history; the tests weren't run for this checklist.

  `2d55daa7ae4` (choose the same local file again) has no client test. The browser test needs it when it runs with Selenium.

  </details>
- [x] Are the comments free of excess archeology? Yes, they describe the code as it is now.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
