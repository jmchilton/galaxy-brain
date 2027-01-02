Run via Opus 5.6 at medium effort.

- [x] What does the user see when it fails? Pairs that look wrong now get a warning, but the upload can still start; when an upload fails, the messages are the same as before.

  <details>

  Read from the code, not run for this checklist.

  **The pairs look wrong (new in this branch)**

  - **In the upload form:** "Check your pairs: 2 of 3 may be wrong. Sort the files by Name from A to Z, or look for a missing file. If the pairs are right, you can start the upload as it is." Each such pair is marked with "Forward and reverse may be swapped." or "These files may not belong together." Before, a wrong pair looked like any other.
  - **In the builder for a single pair:** the same text for the pair, and "If the pair is right, you can create it as it is." Before, it said "The Dataset Pair is ready to be created."
  - **Sorting doesn't help:** the warning stays and still says to sort. This happens with files downloaded from Galaxy when all R1 files have lower history numbers than the R2 files. The check uses the clean names, such as `S1_R1.fastq`, but the table sorts by the full name, `Galaxy5-[S1_R1.fastq].fastqsanger`. The user can change the names in the table and sort again, or add the files in the right order. The form doesn't say so.
  - **The warning is missing:** some names say too little, such as `S1.R1` with `S2.R1`, or `A_fwd` with `B_rev`. The user then sees only the preview, as before, and wrong pairs are uploaded.
  - **The warning is wrong:** for example for `treated_1` with `control_1`. The user can ignore it and start. Library datasets and the builder for a single pair use the full names, so a right pair that is still called `Galaxy5-[S1_R1.fq].fq` and `Galaxy6-[S1_R2.fq].fq` is marked there too.

  **The upload can't start (not changed)**

  - **An odd number of files:** "Start" is disabled, with a red "List of pairs requires an even number of files". If the collection has no name yet, "Collection name is required" comes first. The preview also says "Last file will be skipped (odd number of files)", although nothing can be uploaded. New: if a file is missing in the middle, the pairs after it are usually marked, which helps to find the gap.
  - **Two files are missing:** the number is even, so "Start" works. Only the new warning can show the problem.
  - **Fewer than two files:** "List of pairs requires at least 2 files".

  **The upload fails (not changed)**

  - **An empty local file:** the form lets it start. The progress page then shows "File data is empty for upload item: ..." and nothing is uploaded.
  - **Galaxy refuses the request:** the list and each file show Galaxy's message on the progress page.
  - **The connection drops while a local file is sent:** no message. The form tries again every 10 seconds. Only a refusal with status 403 is shown.
  - **A file can't be fetched:** the whole collection fails, not only its pair. The progress page says "Failed to populate the collection." Opening the collection in the history shows "Failed to fetch collection element(s):" and the reasons, but doesn't add the names of the files.
  - **Library datasets:** if a copy fails, the message is on the list, on that dataset and on those after it. If only the collection can't be made, each dataset says "Uploaded successfully, but collection creation failed".

  For every error on a list, the progress page adds "You can try to manually create the collection from your history." That doesn't help if nothing was uploaded.

  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, they check which file names get a warning, the texts that users see, and the names in the request.

  <details>

  The tests of `findPairProblem` are tables of real-looking file names, in both orders, and include names that must not get a warning. None repeats the patterns of the code.

  `52b756fb74f` (keep the table in sight) has only styles and no unit test. `fcfffcbef88` (show a new row in a low window) has none either, because the test environment has no layout. Both were checked in a browser.

  </details>
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, `99bde614c19` has only an API test and comes first.

  <details>

  It shows that Galaxy already keeps the file names of a pair when they are sent. The later commits have their tests with the change. Read from the history; the tests weren't run for this checklist.

  </details>
- [x] Are the comments free of excess archeology? Yes, they describe the code as it is now.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
