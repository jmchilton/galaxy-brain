Run via Opus 5.6 (`claude-opus-5-6`); effort not known.

**Debrief:** both blocking findings and both optional ones were applied, and the branch is now at `cc91758a7e7`.

- The proposed code was used as written, apart from one variable name.
- Finding 3 was confirmed: with the old code, a collection from an unnamed archive URL stops with `KeyError: 'name'` and the job stays running. An API test covers it.
- The contrived case in finding 1 and the unpacked composite part have no tests.

<details><summary>Full review</summary>

# Thermo-nuclear code quality review

Reviewed `f5f3fed6001` against `origin/release_25.1`. Line numbers are at that commit.

**Verdict: two blocking findings, both structural.** Results are right in every realistic case I ran. The exception is a contrived request (finding 1). `HasChecksums` is the right abstraction and needs no change. `data_fetch.py` stays under 1,000 lines (732, or 708 with the code below).

The full replacement code is at the end. On a scratch copy:

- The 18 tests in `test/unit/app/tools/test_data_fetch.py` pass.
- The rescope review's four request scripts give the same results as the branch, apart from the composite part described in finding 1.
- Ruff and Black pass. Mypy gives the same two errors about `bdbag` stubs as before.
- No API tests were run. The change to `services/tools.py` was checked by dumping and normalizing requests through the models, not through a server.

## Blocking

### 1. Expand an archive where it is used, and drop the marker

`lib/galaxy/tools/data_fetch.py:95-130`, `437-438`, `446`, `488`, `720`

The branch expands everything in a first pass. That pass writes a failure into the request item (`expansion_error`), and the second pass raises it again so that its own `except` catches it four lines later. To find out whether a nested collection failed, line 446 then combines the marker with whether `elements_from` is still there. "It holds no files" is also inferred from a key that wasn't deleted.

That inference can be wrong. Ran, a `list:list` with `allow_failed_collections`, where one element is a good archive that also has a bad `extra_files` archive:

| | Result for that element |
| --- | --- |
| Branch | A dataset in error takes the nested collection's place, which the comment on line 445 says can't happen |
| Code below | The nested collection, with its files |

Nobody needs that request, but the request model accepts both fields on one element. It shows that the marker doesn't record what the code needs to know.

**Fix:** an archive is one more kind of item, so `_resolve_item` expands it and resolves what it holds. `extra_files` are expanded where they are copied. The existing `try` then covers every failure. These go away:

- the `expansion_error` key, and the raise that only exists to be caught
- the `expand_elements_from` closure, which changed its argument
- `_leaf_items` and `_for_each_src`
- the separate path for a target that is an archive

A failed element keeps its `elements_from`, so the rule for nested collections reads the resolved elements only.

Behaviour that changes:

- **A composite part with `elements_from`** is no longer unpacked. The unpacked files were never used: the part was always the archive file itself. So a part that isn't a valid archive is now imported as given, not put in error. Its checksum is still checked.
- **A deferred dataset's `extra_files`** are no longer fetched or checked. They were fetched and then ignored.
- **An unnamed archive** in a collection gets a name (finding 3).

**Merging to `dev`:** both versions give 11 conflict blocks in a direct merge of this file, so this costs nothing extra. Two things to do there:

- `_can_download_in_advance` must return `False` for an item with `elements_from`. This replaces the `expansion_error` check that the rescope review asked for.
- For a target that is an archive, apply `rows` to the resolved elements, because its elements don't exist earlier.

### 2. The SHA key names belong in the API layer, where `dev` already fixed them

`lib/galaxy/tools/data_fetch.py:593-602`, `lib/galaxy/webapps/galaxy/services/tools.py:179`, `224`, `233`, `250`

`_item_hashes` looks for both `SHA-1` and `SHA1`, because the request model writes its field names. `dev` did the same in `54a5f271877` and removed it three days later in `ac824f80948`. It now dumps the request by alias, so `replace_request_syntax_sugar` folds every key into `hashes`, as it already does for MD5. The branch picked the commits around those two but wrote the abandoned version again. On `dev`, its docstring would be false.

**Fix:** pick the `services/tools.py` part of `ac824f80948`, which applies here with `patch` (offsets and some fuzz; the result is below), and read `HASH_NAMES` alone in `_item_hashes`. Ran for a target, an element, its `extra_files` and a composite part: each has all three checksums in `hashes` after normalizing, and no SHA keys left over. It also leaves out nulls, so `allow_failed_collections: null` no longer reaches the job.

Name the source commit in the message. A plain `cherry-pick -x` would conflict in `data_fetch.py`, whose part isn't needed.

## Optional

### 3. An unnamed archive in a collection has no element identifier

`lib/galaxy/tools/data_fetch.py:476-485`

Not new. Ran: a good archive without a `name` in a `list:list` resolves to a nested element without a name. `persist_elements_to_hdca` then reads `element["name"]` (`discover.py:816`), which would raise while the job is being finished. That looks like the hang `3de2fe76958` fixed for failed downloads, but I only read this part. Uploaded files always get a name, so it takes a URL or a path. The code for finding 1 fixes it in one line:

```python
            name = _has_src_to_name(item, "unnamed")
            return {**item, "name": name, "elements": elements_tree_map(_resolve_item_capture_error, elements)}
```

If you take it, give it an API test.

### 4. The directory check is inside the checksum loop

`lib/galaxy/tools/data_fetch.py:583-589`

It doesn't depend on the checksum. Check once, before the loop:

```python
    if not is_dataset and (hashes := _item_hashes(item)):
        if os.path.isdir(path):
            raise UploadProblemException("A checksum cannot be verified for a directory.")
        for hash_dict in hashes:
            _handle_hash_validation(hash_dict["hash_function"], hash_dict["hash_value"], path)
```

## Considered and rejected

- **Keep the first pass, but return the failures in a dict keyed by `id(item)`,** as `dev` does for downloads. This removes the key from the request, but keeps both passes and the raise.
- **Move `HasChecksums` off elements that have no file of their own** (nested and composite elements), where a checksum is accepted and ignored. Elements refuse unknown fields, so requests that work today would fail. Not for a release branch.
- **Split up the rest of `_fetch_target`.** It's still long, but what remains is composite and primary dataset handling that this branch doesn't touch.
- **Change the picked lines in `discover.py`.** They are correct here.

## Tried code

Applies to `f5f3fed6001`.

```diff
--- a/lib/galaxy/tools/data_fetch.py
+++ b/lib/galaxy/tools/data_fetch.py
@@ -34,7 +34,6 @@
 from galaxy.util.bunch import Bunch
 from galaxy.util.compression_utils import CompressedFile
 from galaxy.util.hash_util import (
-    HASH_NAME_ALIAS,
     HASH_NAMES,
     HashFunctionNameEnum,
     verify_hash,
@@ -92,42 +91,8 @@
     destination = target.get("destination", None)
     assert destination, "No destination defined."
 
-    def expand_elements_from(target_or_item):
-        items = None
-        if elements_from := target_or_item.get("elements_from", None):
-            if elements_from == "archive":
-                decompressed_directory = _decompress_target(upload_config, target_or_item)
-                items = _directory_to_items(decompressed_directory)
-            elif elements_from == "bagit":
-                _, elements_from_path, _ = _has_src_to_path(upload_config, target_or_item, is_dataset=False)
-                items = _bagit_to_items(elements_from_path)
-            elif elements_from == "bagit_archive":
-                decompressed_directory = _decompress_target(upload_config, target_or_item)
-                items = _bagit_to_items(decompressed_directory)
-            elif elements_from == "directory":
-                _, elements_from_path, _ = _has_src_to_path(upload_config, target_or_item, is_dataset=False)
-                items = _directory_to_items(elements_from_path)
-            else:
-                raise Exception(f"Unknown elements from type encountered [{elements_from}]")
-
-        if items:
-            del target_or_item["elements_from"]
-            target_or_item["elements"] = items
-
-    for item in _leaf_items([target]):
-        try:
-            _for_each_src(expand_elements_from, item)
-            if item.get("elements_from"):
-                raise Exception("It holds no files.")
-        except Exception as e:
-            item.pop("elements", None)
-            item["expansion_error"] = f"Error expanding elements/items for upload destination. {str(e)}"
-
-    if "expansion_error" in target:
-        items = [target]
-    else:
-        assert target.get("elements") is not None, f"No element definition found for destination [{destination}]"
-        items = target["elements"]
+    has_elements = target.get("elements") is not None or target.get("elements_from")
+    assert has_elements, f"No element definition found for destination [{destination}]"
 
     fetched_target = {}
     fetched_target["destination"] = destination
@@ -159,7 +124,14 @@
         return target_metadata
 
     def _resolve_item(item):
-        # Might be a dataset or a composite upload.
+        # Might be an archive or directory of items, a dataset or a composite upload.
+        if item.get("elements_from"):
+            elements = _expand_elements_from(upload_config, item)
+            if not elements:
+                raise Exception(f"{EXPANSION_ERROR} It holds no files.")
+            name = _has_src_to_name(item, "unnamed")
+            return {**item, "name": name, "elements": elements_tree_map(_resolve_item_capture_error, elements)}
+
         requested_ext = item.get("ext", None)
         registry = upload_config.registry
         datatype = registry.get_datatype_by_extension(requested_ext)
@@ -390,7 +362,10 @@
                                 safe_makedirs(parent_dir)
                             shutil.move(src_path, file_output_path)
 
-                walk_extra_files(extra_files.get("elements", []))
+                if extra_files.get("elements_from"):
+                    walk_extra_files(_expand_elements_from(upload_config, extra_files))
+                else:
+                    walk_extra_files(extra_files.get("elements", []))
 
             # TODO:
             # in galaxy json add 'extra_files' and point at target derived from extra_files:
@@ -434,25 +409,46 @@
 
     def _resolve_item_capture_error(item):
         try:
-            if "expansion_error" in item:
-                raise Exception(item["expansion_error"])
             return _resolve_item(item)
         except Exception as e:
             rval = {"name": _has_src_to_name(item, "Failed Dataset"), "error_message": str(e)}
+            if item.get("elements_from"):
+                # Tells a nested collection that failed from a dataset that failed.
+                rval["elements_from"] = item["elements_from"]
             return _copy_and_validate_simple_attributes(item, rval)
 
-    elements = elements_tree_map(_resolve_item_capture_error, items)
+    (resolved_target,) = elements_tree_map(_resolve_item_capture_error, [target])
+    # A target that can't be expanded is itself the element in error.
+    elements = resolved_target.get("elements", [resolved_target])
+    failed_elements = list(_failed_elements(elements)) if is_collection else []
     # A dataset in error can't stand in for a nested collection, so that always fails the whole collection.
-    nested_collection_failed = any("expansion_error" in i and i.get("elements_from") for i in _leaf_items(items))
-    fail_on_element_error = is_collection and (nested_collection_failed or not upload_config.allow_failed_collections)
-    if fail_on_element_error and (element_errors := list(_element_errors(elements))):
-        details = "\n".join(f"- {identifier}: {message}" for identifier, message in element_errors)
+    if any("elements_from" in e or not upload_config.allow_failed_collections for _, e in failed_elements):
+        details = "\n".join(f"- {identifier}: {e['error_message']}" for identifier, e in failed_elements)
         fetched_target["error_message"] = f"Failed to fetch collection element(s):\n\n{details}"
         elements = []
     fetched_target["elements"] = elements
     return fetched_target
 
 
+EXPANSION_ERROR = "Error expanding elements/items for upload destination."
+
+
+def _expand_elements_from(upload_config: "UploadConfig", item: dict[str, Any]) -> list[dict[str, Any]]:
+    """Return the items in the archive or directory that ``item`` points at."""
+    elements_from = item["elements_from"]
+    try:
+        if elements_from == "archive":
+            return _directory_to_items(_decompress_target(upload_config, item))
+        elif elements_from == "bagit_archive":
+            return _bagit_to_items(_decompress_target(upload_config, item))
+        elif elements_from in ("bagit", "directory"):
+            _, path, _ = _has_src_to_path(upload_config, item, is_dataset=False)
+            return _bagit_to_items(path) if elements_from == "bagit" else _directory_to_items(path)
+        raise Exception(f"Unknown elements from type encountered [{elements_from}]")
+    except Exception as e:
+        raise Exception(f"{EXPANSION_ERROR} {e}") from e
+
+
 def _bagit_to_items(directory):
     bdbag.bdbag_api.resolve_fetch(directory)
     bdbag.bdbag_api.validate_bag(directory)
@@ -485,22 +481,16 @@
     return new_items
 
 
-def _leaf_items(items: list[dict[str, Any]]) -> Iterator[dict[str, Any]]:
-    for item in items:
-        if "elements" in item:
-            yield from _leaf_items(item["elements"])
-        else:
-            yield item
-
-
-def _element_errors(elements: list[dict[str, Any]], parent_names: tuple[str, ...] = ()) -> Iterator[tuple[str, str]]:
-    """Yield the identifier and error message of each resolved element that wasn't fetched or validated."""
+def _failed_elements(
+    elements: list[dict[str, Any]], parent_names: tuple[str, ...] = ()
+) -> Iterator[tuple[str, dict[str, Any]]]:
+    """Yield the identifier of each resolved element that wasn't fetched or validated, and the element."""
     for element in elements:
         names = (*parent_names, element.get("name") or "unnamed")
         if "elements" in element:
-            yield from _element_errors(element["elements"], names)
+            yield from _failed_elements(element["elements"], names)
         elif "error_message" in element:
-            yield ":".join(names), element["error_message"]
+            yield ":".join(names), element
 
 
 def _directory_to_items(directory):
@@ -580,25 +570,22 @@
         if name is None:
             name = os.path.basename(path)
 
-    if not is_dataset:
-        # Actual target dataset will validate and put results in dict
-        # that gets passed back to Galaxy.
-        for hash_dict in _item_hashes(item):
-            if os.path.isdir(path):
-                raise UploadProblemException("A checksum cannot be verified for a directory.")
+    # Actual target dataset will validate and put results in dict
+    # that gets passed back to Galaxy.
+    if not is_dataset and (hashes := _item_hashes(item)):
+        if os.path.isdir(path):
+            raise UploadProblemException("A checksum cannot be verified for a directory.")
+        for hash_dict in hashes:
             _handle_hash_validation(hash_dict["hash_function"], hash_dict["hash_value"], path)
     return name, path, is_link
 
 
 def _item_hashes(item: dict[str, Any]) -> list[dict[str, Any]]:
-    """Collect the checksums in an item's ``hashes`` list and in its MD5 and SHA keys.
-
-    The API's request model writes ``SHA-1`` as ``SHA1``, so look for both spellings.
-    """
+    """Collect the checksums in an item's ``hashes`` list and in its MD5 and SHA keys."""
     hashes = list(item.get("hashes") or [])
-    for key in (*HASH_NAMES, *HASH_NAME_ALIAS):
-        if hash_value := item.get(key):
-            hashes.append({"hash_function": HASH_NAME_ALIAS.get(key, key), "hash_value": hash_value})
+    for hash_function in HASH_NAMES:
+        if hash_value := item.get(hash_function):
+            hashes.append({"hash_function": hash_function, "hash_value": hash_value})
     return hashes
 
 
@@ -717,16 +704,5 @@
     return link_data_only, link_data_only_explicit
 
 
-def _for_each_src(f, obj):
-    if isinstance(obj, list):
-        for item in obj:
-            _for_each_src(f, item)
-    if isinstance(obj, dict):
-        if "src" in obj:
-            f(obj)
-        for value in obj.values():
-            _for_each_src(f, value)
-
-
 if __name__ == "__main__":
     main()
```

```diff
--- a/lib/galaxy/webapps/galaxy/services/tools.py
+++ b/lib/galaxy/webapps/galaxy/services/tools.py
@@ -176,7 +176,9 @@
                 )
             )
 
-    return [target.model_dump(mode="json", exclude_unset=True) for target in TargetsAdapter.validate_python(targets)]
+    return TargetsAdapter.dump_python(
+        TargetsAdapter.validate_python(targets), mode="json", by_alias=True, exclude_unset=True, exclude_none=True
+    )
 
 
 class ToolsService(ServiceBase):
@@ -221,7 +223,7 @@
         data_landing_payload: CreateDataLandingPayload,
     ) -> CreateToolLandingRequestPayload:
         request_version = "1"
-        payload = data_landing_payload.model_dump(exclude_unset=True)["request_state"]
+        payload = data_landing_payload.model_dump(by_alias=True, exclude_unset=True, exclude_none=True)["request_state"]
         for target in payload["targets"]:
             # The claimant runs the landing, so it may only import into their own history.
             if target["destination"]["type"] in ("library", "library_folder"):
@@ -230,7 +232,9 @@
         validated_back_to_model = TargetsAdapter.validate_python(payload["targets"])
         request_state = {
             "request_version": request_version,
-            "request_json": {"targets": TargetsAdapter.dump_python(validated_back_to_model, exclude_unset=True)},
+            "request_json": {
+                "targets": TargetsAdapter.dump_python(validated_back_to_model, by_alias=True, exclude_unset=True)
+            },
             "file_count": "0",
         }
         return CreateToolLandingRequestPayload(
@@ -247,7 +251,8 @@
         fetch_payload: Union[FetchDataFormPayload, FetchDataPayload],
         files: Optional[list[UploadFile]] = None,
     ) -> JobCreateResponse:
-        payload = fetch_payload.model_dump(exclude_unset=True)
+        # By alias, so SHA keys come out under the names replace_request_syntax_sugar folds into hashes.
+        payload = fetch_payload.model_dump(by_alias=True, exclude_unset=True, exclude_none=True)
         request_version = "1"
         history_id = payload.pop("history_id")
         clean_payload = {}
```

</details>
