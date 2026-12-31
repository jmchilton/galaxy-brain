# Debrief: wrong checksum in a collection

## Result

The finding is right about the releases, and out of date about `dev`. Checked on 2026-12-31 with an API test ([reproduce_bad_checksums.py](reproduce_bad_checksums.py), run from `lib/galaxy_test/api/`):

| Case | 25.1 and 26.2 | `dev` (`83f14d24a3d`) |
| --- | --- | --- |
| `list:paired`, forward's MD5 on both files | collection ok, reverse ok with 0 bytes | collection ok, reverse in error |
| `list`, one wrong MD5 | collection ok, file ok with 0 bytes | collection ok, file in error |
| same, `allow_failed_collections` | collection ok, file ok with 0 bytes | collection ok, file in error |
| `list`, one failed download | collection failed, with reason | same |
| single dataset, wrong MD5 | file in error, with reason | same |

[#25490](https://github.com/galaxyproject/galaxy/pull/25490) (merged to `dev` on 2026-12-28, milestone 27.0) fixed the element's state. It has no backport. What it leaves is the collection's state, and all of the releases.

## Duplicates

No issue or PR covers it. Nearby: #25490 (above), [#25489](https://github.com/galaxyproject/galaxy/pull/25489) (checksums on unpacked archives and SHA keys, `dev` only), [#23642](https://github.com/galaxyproject/galaxy/issues/23642) (structured records of fetch failures), [#24407](https://github.com/galaxyproject/galaxy/pull/24407) (a tool job that fails before it writes a collection). Nothing in galaxy-brain covers it either.

## Oldest release

25.1, the oldest supported release. The code in `data_fetch.py` is from 2020 and is the same in 25.0.

## Trial fix

On 25.1, adding elements with an `error_message` to `failed_elements` in `_resolve_item_capture_error` made both bad collections fail with the checksum message. The 18 tests in `test/unit/app/tools/test_data_fetch.py` passed. `allow_failed_collections` still gave an empty `ok` file, so a release also needs the `_populate_elements` part of #25490.

Raising on a mismatch instead is not as good: the error element would lose its name, source and hashes, for single datasets too.

## Choices for the implementer

- **Fail the whole collection, or only the file?** The proposal fails the collection, like a failed download. That also leaves out the good files, and only API users can set `allow_failed_collections`; the browser has no setting for it. On `dev` this changes what #25490 shows by default, a collection with one red file.
- **How much to take to a release.** The `data_fetch.py` change is enough for the default case. The `_populate_elements` change also makes `info` and element states behave differently for collections that tools discover.

## One checksum column beside two links

Left out: it's a separate question, about workbooks and not the fetch job. `_split_paired_data_if_needed` in `lib/galaxy/tools/fetch/workbooks.py` splits **two** checksum columns between the two files, but copies a single one to both, so one file always fails. Refusing such a workbook would be a small change in `parse`. With this issue fixed, the import fails with the checksum message instead of giving an empty file, so it matters less. It's worth its own small item, perhaps with finding 30, which is about checksum columns too.

## Review

A fresh subagent checked the proposal against the logs, the code and the cited PRs, and confirmed it. It edited the wording, and added to the proposal that a failed collection leaves out the good files and that the browser can't opt out. It leaves one question for John: whether one wrong checksum should fail the whole collection.
