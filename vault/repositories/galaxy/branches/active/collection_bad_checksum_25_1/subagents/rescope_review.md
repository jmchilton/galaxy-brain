Run via Opus 5.6 (`claude-opus-5-6`); effort not known.

# Rescope review debrief

Acted on 1 to 5. A failed archive is now a failed element like any other, in every kind of target, so the separate path for collections is gone. With `allow_failed_collections`, a bad `extra_files` archive or composite part puts only its own element in error. The message names the archive. An archive without files gives a reason, and a checksum on a directory gets a clear message. The API description now covers archives that can't be fetched or checked.

Different from the suggested fix:

- An empty `extra_files` archive is still accepted, as it is today. Only an empty archive that should have given datasets fails.
- For a collection, the other files are now downloaded before a bad archive fails it, as with a failed download. The message then lists every failure.

Not acted on:

- 6, checksums that are still ignored: on a `src: composite` element itself, and lower-case `md5` on targets and `extra_files`. Not new. The PR text shouldn't say that every checksum is checked.

For the merge into `dev`: skip items with `expansion_error` in `_can_download_in_advance`. The rest is under "Merging forward" below.

Two separate findings for John, under "Not for this branch": the rule builder sends checksum names that the API refuses, and a good archive in an `hdas` target may leave an empty dataset.

<details><summary>Full review</summary>

# Rescope review

Reviewed `f8d16f2fbf8...e3ba26e5d35`, with the whole branch for context. "Ran" means small scripts that call `data_fetch.main`, the request models or `as_form` directly (`/var/tmp/bcc/rr/r1.py` to `r4.py`). No server, API test or existing test suite was run.

**Verdict:** the per-item expansion and the model change work as described. One thing should be fixed before hardening: with `allow_failed_collections`, a bad `extra_files` checksum still fails the whole collection, which contradicts the new field's description. The merge into `dev` needs care in one place that git won't flag.

## Must fix

### 1. `allow_failed_collections` doesn't cover a bad `extra_files` archive

`lib/galaxy/tools/data_fetch.py:128-130`, `lib/galaxy/schema/fetch_data.py:283-290`

A collection expands the whole target in one `try`. That's right for an archive that would become a nested collection. It's wrong for an archive in an element's `extra_files`, or for one part of a composite dataset. There the element is one dataset, and a dataset in error can stand in for it. The comment on line 129 doesn't hold for these.

Ran, a `list` with one good file, `allow_failed_collections: true`:

| Wrong MD5 on | Result |
| --- | --- |
| the other element | collection kept, that element in error |
| the other element's `extra_files` | whole collection fails |

The field's description promises the first result for files that "don't match their checksum". This expansion is also what lets the API check `extra_files` checksums, so users can now reach the second.

**Fix:** use the per-item loop for every destination, and fail the collection only when the item itself is the archive.

```python
for item in _leaf_items([target]):
    if item_error := expand_all_elements_from(item):
        if is_collection and ("elements_from" in item or "elements" in item):
            # A dataset in error can't stand in for a nested collection, so the whole collection fails.
            expansion_error = item_error
            break
        item.pop("elements", None)
        item["expansion_error"] = item_error
```

Ran on a patched copy: the bad element is in error and the good one is kept. Without the setting, the collection still fails, and the message now names the element (`- x: Error expanding ...`). The `hdas`, library and nested results stay the same.

## Optional

### 2. An archive that holds nothing gives no reason (recommended, not new)

`data_fetch.py:113` and `:144`

`if items:` treats an empty archive as if it had never been expanded. Ran:

| Empty archive | Result |
| --- | --- |
| zip or tar as the target | the job crashes on the assertion, so every other target in the request is lost too |
| zip as an item | in error, with `list index out of range` |
| tar as an item | the tar itself is imported as an `ok` dataset |
| tar as a subcollection of a `list:list` | a dataset takes the subcollection's place |

`release_25.1` has the same `if items:` and assertion. But item 1 of the rescope promises a reason when an archive fails outside a collection, and this is the remaining case.

**Fix:** after the `elements_from` branches, `if not items: raise Exception("It holds no files.")`. Ran on the patched copy: all of these then give a reason, and the other targets are imported. An empty `extra_files` archive, accepted today, would then fail too.

### 3. The field's description is narrower than the behaviour

`fetch_data.py:286-288` says an archive "that can't be unpacked" always fails the collection. So does one that can't be downloaded or has a wrong checksum. Suggest: "An archive that can't be fetched, checked or unpacked always fails the whole collection."

### 4. A collection's message doesn't say which archive failed

`data_fetch.py:122`. Ran, a `list:list` of two named archives, the second with a wrong MD5: the message has the two checksums but no name. Plain files are named. Adding the item's name where `expansion_error` is set in the loop above would match them. Not new.

### 5. A checksum on a directory target gives a raw error

Ran, `elements_from: directory` with an MD5 on the target: `[Errno 21] Is a directory: '...'`. The checksum used to be dropped and the import worked. Failing is right, but `dev` has a clearer message for directory datasets ("cannot be verified for a directory"). `_has_src_to_path` could say the same.

### 6. Checksums that are still ignored

- On an element with `src: composite` (ran: the dataset is built with no message). Its parts are checked.
- Lower-case `md5` on a target or `extra_files`. These models drop unknown keys, while an element refuses them.

Neither is new. Avoid saying in the PR text that every checksum is checked.

## Merging forward

### `dev`: a failed archive would be downloaded again

`dev` starts URL downloads in advance for every leaf item (`_start_url_downloads`, `_can_download_in_advance`). An item with `expansion_error` is still a leaf with `src: url`, and nothing there excludes it. When a target has two or more such URLs and `fetch_url_max_parallel_downloads` is above 1 (the sample config has 1), the archive that just failed is downloaded a second time. Nobody reads the result, and the job may wait for it. The final result is still correct, so no test would show it. This comes from reading the code.

**Fix in the merge:** return `False` from `_can_download_in_advance` when `"expansion_error" in item`.

### The rest

Trial merges of the two files, in conflict blocks:

| Into | `data_fetch.py` | `fetch_data.py` |
| --- | --- | --- |
| 26.0 | 2 | 0 |
| 26.1 | 3 | 0 |
| 26.2 | 4 | 5 |
| `dev` | 8 | 5 |

These are direct merges. A real merge forward goes one release at a time, so it meets fewer at each step. For `dev`:

- `_leaf_items` exists on both sides with the same body. Keep one.
- Keep `dev`'s `rows` block, inside the final `else` where `items` comes from the target, and its `downloads` variable.
- Keep `_start_url_downloads` around `elements_tree_map`, and drop `failed_elements`.
- `_has_src_to_name` has a different signature on each side.
- `dev` returns early from `_has_src_to_path` for `prefer_links`. Keeping that would undo this branch's check of linked archives.
- `_resolve_directory_item` looks for `HASH_NAMES` only, so it would miss `SHA1`. Use `_item_hashes`.

## Checked, no problem found

- **Nested library folders:** ran with a bad archive, a good archive and a good file two folders down. Each ends up in its folder.
- **Composite items:** a part that is a bad archive puts its own dataset in error, and the file beside it is imported.
- **Targets that are archives:** one failed element, named after the target or its URL.
- **The marker key:** it never reached `galaxy.json` in any run. A request can't set it on an element, because elements refuse unknown keys, and targets drop it.
- **Datasets created in advance:** a failed archive keeps its `object_id`, so the existing dataset gets the error.
- **`null` values:** `MD5: null` and `hashes: null` on targets and `extra_files` pass the models and are ignored by the job. A form without `allow_failed_collections`, or with an empty one, sends `null`, which counts as off. `true` and `false` work. The text `null` gets a 422.
- **Requests now refused:** a malformed checksum on a target or `extra_files`, such as `hash_function: "md5"`, and a value for `allow_failed_collections` that isn't a boolean. Both are reasonable. The string `"false"` in a JSON request used to count as on, and is now off.
- **Union matching:** the added fields didn't change which target model was picked in any case tried, FTP targets included.
- **Data landings:** a target's checksums now survive the second validation, `null` ones too. Landings still can't set `allow_failed_collections`, as the scope evaluation decided.
- **Workbook and landing tables:** they read checksums from elements only, and refuse targets without `elements`, so the new fields don't reach them.
- **Code shape:** `HasChecksums` is a good shared base. The tests cover behaviour and none were weakened.

## Not for this branch

- **The rule builder sends checksum names the API refuses.** `client/src/components/RuleCollectionBuilder.vue:1942-1944` sends `SHA1` and `SHA256`, but the model accepts only `SHA-1` and `SHA-256` (ran: `SHA1` is refused). The SHA-512 key is misspelled `hash_sha515`, so that column is ignored without a message. Worth its own finding.
- **A good archive in an `hdas` target probably leaves an empty dataset.** `_precreate_fetched_hdas` makes one for the archive item, and `persist_hdas` only fills those of files. From reading, not run.

</details>
