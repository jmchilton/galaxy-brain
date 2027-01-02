# Codex review

Run via gpt-6.2-sol at high effort, on `88fd3a3345f`. I acted on two of its four findings. Its command sandbox doesn't start on this machine, so it got the diff and the changed files as text, and read the rest of `release_26.1` on GitHub. It ran no tests.

## Fixed

- **A long extension was not recognised:** the second `reads.fastqsanger` became `reads.fastqsanger_1`. Deferred links get their datatype from the name, so it would have been `data`. The number now goes before an extension of any length.
- **A link without a file name** was called after the whole link. It is called `New File` now, like other files without a name.

## Not fixed

- **A number can make a name longer than the 255 characters that the database allows.** Only names of 254 characters or more, and then the import fails with an error instead of losing a file.
- **Two ways around the numbering:** `processDirectBatch` has no caller outside its tests. A collection of library datasets that was interrupted before an upgrade can still have repeated names, and the server refuses it with a message. No file is lost.
