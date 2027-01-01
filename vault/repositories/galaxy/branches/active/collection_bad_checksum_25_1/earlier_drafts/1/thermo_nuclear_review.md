Run via Opus 5.6 (`claude-opus-5-6`); effort not known.

**Debrief:** nothing was blocking. All four optional findings were applied, and the branch is now at `09ffe8347c0`. Finding 1 has a test with an uploaded archive.

<details><summary>Full review</summary>

# Thermo-nuclear code quality review

Reviewed `03e02112310` against `origin/release_25.1`. Line numbers are at that commit.

**Verdict: nothing blocking.** Collecting failures from the resolved tree (`_element_errors`) is the right abstraction. It replaces a list that a nested function filled as a side effect, treats both kinds of failure the same, and gets nested names for free. No file crosses 1,000 lines because of this branch (`data_fetch.py` is 716; the test file was already 1,318).

I applied findings 1 to 4 together to a scratch copy of `data_fetch.py`. All 18 tests in `test/unit/app/tools/test_data_fetch.py` pass with it. A script of 15 requests gives the same results as the branch, apart from the changes described in 1 and 3. No API tests were run.

## Findings

### 1. Optional, but I would do it: archive checksums are only checked for URLs

`lib/galaxy/tools/data_fetch.py:570-574`, in `_has_src_to_path`.

The check is inside the `src == "url"` branch, though a checksum has nothing to do with where the file came from. Two cases skip it:

- `src: path`. Uploaded files also arrive this way: `replace_file_srcs` in `lib/galaxy/tools/actions/upload.py:107` turns `files` into `path`. Ran: a zip given as `src: path`, with `elements_from: archive` and an all-zero MD5, is unpacked without an error. The same zip as a URL fails.
- A file source with `prefer_links`, which returns early at line 563 (from reading, not run).

Composite parts and extra files use the same function, so they have the same gap.

These are picked lines and `dev` has the same gap, so this isn't a regression. It is the bug this branch is about, though. Checking once, where the function returns, covers every source and removes the early return:

```python
            if prefer_links:
                if rel_path.startswith("/"):
                    rel_path = rel_path[1:]
                path = os.path.abspath(os.path.join(file_source.root, rel_path))
                if name is None:
                    name = url.split("/")[-1]
                is_link = True

        if not is_link:
            try:
                path = stream_url_to_file(
                    url, file_sources=upload_config.file_sources, dir=upload_config.working_directory
                )
            except Exception as e:
                raise Exception(f"Failed to fetch url {url}. {str(e)}")

        if name is None:
            name = url.split("/")[-1]
    elif src == "pasted":
        ...
    else:
        ...

    if not is_dataset:
        # Actual target dataset will validate and put results in dict
        # that gets passed back to Galaxy.
        for hash_dict in item.get("hashes") or []:
            _handle_hash_validation(hash_dict["hash_function"], hash_dict["hash_value"], path)
    return name, path, is_link
```

The `name` lines inside `if prefer_links` can then go too. One effect to accept: a checksum on a directory (`elements_from: directory` or `bagit`), ignored today, would now fail, because a directory can't be hashed. If you take this, put it in its own commit after the picks, with a test that uses `src: files`.

### 2. Optional: a checksum error reaches the result by changing the request item

`lib/galaxy/tools/data_fetch.py:292` and `153-154`.

`_element_errors` makes `error_message` on a resolved element the one sign of failure. A checksum error gets there indirectly: it is written into the input `item`, and `_copy_and_validate_simple_attributes` copies it back out. Nothing else in this file sets `error_message` on an item. Set it on the result instead:

```python
                except Exception as e:
                    error_message = str(e)
```

```python
        if error_message:
            rval["error_message"] = error_message
        if path:
            rval["filename"] = path
```

Then delete lines 153-154.

### 3. Optional: naming a failed item can itself raise

`lib/galaxy/tools/data_fetch.py:442` and `522-535`.

`_has_src_to_name` now runs inside the `except` block, but it can raise (`url.split`, `item["path"]`). That ends the whole job instead of failing one element. Ran: `url: None` crashes the script. The API schema requires `url` and `path`, so I know of no way to reach this through the API. Still, an error handler shouldn't depend on that.

Both callers also add their own `or "... Dataset"`. Let the function own the fallback:

```python
def _has_src_to_name(item: dict[str, Any], default: str) -> str:
    """Name an item as _has_src_to_path would, without resolving it. Never raises, so it can name a failed item."""
    name = item.get("name")
    if name is None:
        src = item.get("src")
        if src == "url":
            name = (item.get("url") or "").split("/")[-1]
        elif src == "path":
            name = os.path.basename(item.get("path") or "")
        elif src == "pasted":
            name = "Pasted Entry"
    return name or default
```

Callers: `_has_src_to_name(item, "Deferred Dataset")` and `_has_src_to_name(item, "Failed Dataset")`. Unnamed pasted items then get the same name whether they work, fail or are deferred.

When merging to `dev`, keep its `_url_name` helper and its comment about DRS names.

### 4. Optional: one decision is split over two conditions

`lib/galaxy/tools/data_fetch.py:447-452`.

`is_collection` picks between a real list and an empty one, and the next line tests that list together with `allow_failed_collections`. State the rule once:

```python
        fail_on_element_error = is_collection and not upload_config.allow_failed_collections
        if fail_on_element_error and (errors := list(_element_errors(elements))):
            details = "\n".join(f"- {identifier}: {message}" for identifier, message in errors)
            fetched_target["error_message"] = f"Failed to fetch collection element(s):\n\n{details}"
            fetched_target["elements"] = None
```

The message text is unchanged.

## Considered and rejected

- **Raise on a wrong checksum, so there is only one kind of failure.** This would remove the `error_message` variable and two conditions in `_resolve_item_with_primary`. But the error result would lose `sources`, `hashes` and `dbkey`, which `_populate_elements` passes on to the failed dataset. Users would no longer see where the file came from or which checksum was expected.
- **Simplify the state handling in `_populate_elements` (`discover.py:404-407`).** It is picked, correct here, and the same on `dev`.
- **Drop the one-item loop in `test_upload_collection_from_archive_url_validates_hash`.** It is picked, and keeping it helps the merge.

## Merging to `dev`

`dev` still has `failed_elements`. Keep its `with _start_url_downloads(...)` block around `elements_tree_map`, drop `failed_elements`, and take this branch's `_element_errors`. For finding 1, `dev` has `download.result() if download else _download_url(...)` in place of the `try`; it goes under the same `if not is_link:`.

</details>
