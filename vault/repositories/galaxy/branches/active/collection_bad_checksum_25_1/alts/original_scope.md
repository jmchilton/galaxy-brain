# `collection_bad_checksum_25_1_alt_original_scope`

The branch at `f8d16f2fbf8`, before the first scope expansion: [View on GitHub](https://github.com/jmchilton/galaxy/tree/collection_bad_checksum_25_1_alt_original_scope).

A wrong checksum on any file or archive in `elements` is noticed, and in a collection it fails the collection and names the file. `allow_failed_collections` works for failed downloads. Only the fetch job and `_populate_elements` change, with no API schema change.

Unlike the main branch, it doesn't show why an archive failed in an `hdas` or library import, ignores checksums on the target and on `extra_files`, and leaves `allow_failed_collections` undocumented and dropped from requests that upload files.
