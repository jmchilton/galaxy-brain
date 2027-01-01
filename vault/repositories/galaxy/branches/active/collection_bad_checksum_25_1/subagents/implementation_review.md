# Implementation review debrief

Acted on 1 (wrong checksums on unpacked archives, composite parts and extra files were ignored; picked the two commits from #25489, test cut down to MD5) and 5 (the failed download's message is now checked on its dataset). The branch is at `c811a98cfbf` with both.

Not acted on:

- 2, same-named elements replace each other with `allow_failed_collections`: not new, and separate from checksums.
- 3, unnamed pasted or composite items are called `Failed Dataset` when they fail: like the existing `Deferred Dataset`, and it only affects items without a name.
- 4, a failed job's `galaxy.json` collection gets `ok` elements: not new.

Also found while acting on 1: a checksum given as a `SHA-1`, `SHA-256` or `SHA-512` key on an element is ignored on 25.1. #25489 fixes it by changing how the server serialises fetch requests. Left to the scope evaluation.

<details><summary>Full review</summary>

Run via Opus 5.6 (`claude-opus-5-6`); effort not known.

# Implementation review

Reviewed `b265805cf2a` against `origin/release_25.1`. Claims marked "ran" come from small scripts that call `data_fetch.main` and `persist_target_to_export_store` directly (`/var/tmp/bcc/s1.py`, `s2.py`, `s3.py`). No Galaxy server or API test was run. The rest is from reading the code.

**Verdict:** the change does what the proposal asks, and I found no bug in the lines it changes. One gap should be closed, or named as out of scope, before hardening: some wrong checksums are still accepted silently.

## Should fix

### 1. Wrong checksums on archives, composite parts and extra files are still ignored

`lib/galaxy/tools/data_fetch.py`, `_has_src_to_path`, the `if not is_dataset:` block.

That block looks for `item["MD5"]`, `item["SHA-1"]` and so on. The server has already moved those keys into `item["hashes"]` (`replace_request_syntax_sugar`, `lib/galaxy/model/store/discover.py:972`), so the check never runs for an API request.

Ran, with requests normalized as the server does it, `destination: hdca`, and an all-zero MD5:

| Wrong checksum on | Result on this branch |
| --- | --- |
| a plain file | collection fails, with the reason |
| a zip URL with `elements_from: archive` | collection built, no error |
| one part of a composite dataset | dataset built, no error |
| one of an element's `extra_files` | dataset `ok`, no error |

**Fix:** pick `2bbabeb4b5d` from #25489 ("Validate unpacked archive URLs from their hashes list", 2 lines added, 4 removed). It doesn't apply cleanly because of nearby context, but the hunk itself carries over. With it, all three cases fail the collection with the reason (ran). An API test for the archive case would cover it. If the branch should stay narrower, say in the PR text that these are not covered.

This check only covers `src: url`. Uploaded or server-path archives (`src: path`) with a checksum stay unchecked, on `dev` too.

## Optional

### 2. With `allow_failed_collections`, a failed element can replace a good one of the same name

`CollectionBuilder.add_dataset` (`lib/galaxy/model/dataset_collections/builder.py`) keeps the last element for each identifier.

Ran, one good and one failed element, both `x.fq`:

- good, then failed: the collection holds only the failed one
- failed, then good: the collection holds only the good one, so the failure shows only on the separate dataset
- two unnamed failures, both called `Failed Dataset`: only one is left

Two successful elements with the same name already collide this way, so it isn't new. Two URLs that end in the same file name are enough to cause it. Nothing is lost when the setting is off, because the message lists every failure. I'd leave it for a separate issue.

### 3. The fallback name differs from the one used on success

`data_fetch.py:442`. `_has_src_to_name` returns nothing for unnamed pasted and composite items. They become `Failed Dataset` when they fail, but `Pasted Entry` or `Composite Dataset` when they work. Returning `Pasted Entry` from `_has_src_to_name` would fix the pasted case and also improve the deferred one (`Deferred Dataset`).

`_has_src_to_name` now also runs inside the exception handler, so anything it raises ends the whole job instead of one element. Ran: `url: null` crashes. The API schema requires a string there, so I found no way to reach this through the API.

### 4. Elements of a failed job's `galaxy.json` collection are still `ok`

`persist_elements_to_hdca` (`discover.py`, called at `output_collect.py:165`) doesn't pass `final_job_state`. The `hdas` branch two lines below does. A tool that writes an `hdca` target to `galaxy.json` and then fails gets `ok` elements. This was so before the branch, and matters little for fetch jobs. Passing the state through would make the two match, but it's a separate change.

### 5. The two `allow_failed_collections` API tests are nearly the same

`test_upload_collection_failed_element_is_error` (picked) and `test_upload_collection_allow_failed_download` differ only in how the file is bad. Leaving the picked one untouched is reasonable. The new one could also check that the failed dataset's `misc_info` holds the reason, which nothing tests for a failed element.

## Answers to the questions

### Failures that still don't reach the collection or the user

- Wrong checksums on archives, composite parts and extra files (finding 1).
- Checksums on deferred elements. Nothing is downloaded, so the element is `deferred` with no message (ran). Expected.
- Missing composite parts. The code has `pass` where an error is planned, so a composite with no parts is built without a message (ran). Not new.
- An element whose metadata can't be set. It gets `failed_metadata` on the dataset, and the collection stays populated. Same as other tools.
- If two checksums on one file are wrong, only the last is reported.

Expansion errors (a bad archive or bag, nested or not) fail the whole target even with `allow_failed_collections`. That is unchanged and reported.

### `hdas` and library targets, now that a failed element has a name

- **Placeholders passed by `object_id`:** `create_dataset` sets the name whenever it isn't `None`, so a failure now writes the name too. For named, URL and path items it's the name the placeholder already has (`_precreate_fetched_hdas` derives it the same way). An unnamed pasted item changes from `Unnamed dataset` to `Failed Dataset`. If the user renamed the placeholder while it ran, a failure now overwrites that, as success already does.
- **`hdas` without placeholders (`elements_from`):** failed files change from `Unnamed dataset` to their file name. Better.
- **Library:** the `LibraryDataset` used to be created with the name `None`. It now has a real one. Better.
- State and message are unchanged for both.

### The `_populate_elements` change

- **Ordinary tools, pattern discovery:** no change in state, and `info` stays unset unless a pattern has a group named `info`.
- **Ordinary tools, `from_provided_metadata`:** an `info` in the tool's metadata is now kept. A `state` applies only to its own element; before, it also applied to every later element in the chunk.
- **Failed jobs:** every element of a declared collection is still in error. Finding 4 is the exception, and it isn't new.
- **Deferred elements:** ran `deferred, good, failed`. Before: all three `deferred`. Now: `deferred`, `ok`, `error`.
- **Extended metadata:** `SessionlessJobContext` uses the same `_populate_elements`. An export and import with `serialize_dataset_objects=True`, which extended metadata also uses, kept each state and info (ran). The import also carries `populated_state_message` (`model/store/__init__.py:932`). A full extended metadata job wasn't run.
- **Visibility:** `create_dataset` makes a dataset in error visible unless the job is part of a mapped run. A failed element therefore also appears in the history on its own, next to the collection. Same as `dev`.

### Missing, duplicate or odd names

- Missing: named from the URL or path, otherwise `Failed Dataset`. Without a name the import crashed (ran), which fits the stuck job in the debrief.
- Empty (`""`, or a URL ending in `/`): `Failed Dataset`.
- Duplicate: finding 2.
- A nested group without a name shows as `unnamed:b` in the message (ran). If nothing fails, `persist_elements_to_hdca` still reads `element["name"]` and raises. Not new.

## Fit with `release_25.1`

- The six picks fit. `discovered_state`, `effective_state` and `as_dict` exist there and behave as the picks expect. The sample sheet commits aren't needed.
- Trial merges: this branch adds no conflicts with 26.0, 26.1 or 26.2 in the files it touches. With `dev` it conflicts in `data_fetch.py` and `test_dataset_collections.py`. In `data_fetch.py`, keep `dev`'s `_start_url_downloads` block around `elements_tree_map` and drop its `failed_elements`.

## Code quality

Collecting errors from the resolved tree (`_element_errors`) is a better shape than appending in the exception handler. It handles both kinds of failure in one place, and the nested names come at no extra cost. No tests were weakened. The new tests are API tests, which suits this change.

</details>
