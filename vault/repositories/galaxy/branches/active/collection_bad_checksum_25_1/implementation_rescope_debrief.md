# Rescope debrief

The [first scope evaluation](earlier_drafts/1/scope_evaluation.md) recommended expanding with three small items, and all three were added. The original scope is kept as an [alt branch](alts/original_scope.md).

1. **An archive that fails outside a collection gives its reason.** In an import into a history or a library, one bad archive left out every file of the target and said nothing. An API test on the original scope showed the result: an `ok`, empty dataset. Each item is now expanded on its own. One that fails becomes a dataset in error with the reason, and the files beside it are imported. An archive that should have become a nested collection still fails the whole collection, with `allow_failed_collections` too, because a dataset can't stand in for it. The [review](subagents/rescope_review.md) extended this to archives without files, and to `extra_files` inside a collection.
2. **Checksums on an archive target and on `extra_files` are checked.** The request model dropped them. The checksum fields of an element moved to a base class, `HasChecksums`, that targets and `extra_files` share.
3. **`allow_failed_collections` is a documented field of the fetch API.** It was dropped from requests that upload files. It's optional rather than `false` by default, because a default would make it required in the client's generated types.

Items 2 and 3 only add optional fields to the API, but they do change `schema.ts` on a release branch.

Left out, as the evaluation advised: keeping the rest of a collection when one archive fails, elements with the same name replacing each other, and `ok` elements in a failed job's `galaxy.json` collection.

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/collection_bad_checksum_25_1/differential-review/snapshots/20270101T000407Z-implementation-edf8baa84ce6.json
  implementation @ edf8baa84ce6 vs origin/release_25.1 (merge-base a8120bf2f917)
  since 20261231T224228Z-implementation-b265805cf2a7:
    commits: 6 same, 0 rebased, 1 changed, 16 new, 2 dropped
    hunks:   2 carried, 2 changed, 32 new, 4 dropped
    new     3619770f21d7 Don't assume the hid of a fetched collection in upload tests
    new     9b51115d8902 Check that fetch validates and records hashes given as SHA keys
    new     b294982ced98 Check that a bad hash on an unpacked archive URL is refused
    new     bc1b7cb0ae60 Validate unpacked archive URLs from their hashes list
    new     4564558d2ef3 Collect a fetched item's checksums in a helper
    new     8841435a50d3 Give _has_src_to_path a single return
    new     cf2517d70fab Set a checksum error on the fetched element directly
    new     51c02c1238f1 Check fetched collections with a bad checksum or a failed download
    new     19fdb97d50ae Keep the name of a collection element that fails to download
    new     08511cb8bc00 Check every checksum a fetch request gives
    changed f8d16f2fbf8f Fail a fetched collection when a file fails its checksum (1 differing hunk)
    new     4783c8363ad3 Check that a failed archive gives a reason outside a collection
    new     6b09bc6d0c8a Give the reason when an archive can't be expanded
    new     c426af5f4bd1 Check the checksum of an archive target and of extra files
    new     66e94e094b0d Take a checksum for an archive target and for extra files
    new     90253e7ce0f6 Document allow_failed_collections in the fetch API
    new     edf8baa84ce6 Rebuild the client API schema
```
