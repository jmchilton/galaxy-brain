Run via gpt-6.2-sol at high effort.

# Codex review debrief

Codex reviewed `03e02112310` and gave seven findings. Four were fixed, and the branch is now at `09ffe8347c0`. Two went to the scope evaluation, and one was left. It couldn't run commands in its sandbox, so it read the code and ran no tests.

Fixed:

- **SHA keys ignored** (`SHA-1`, `SHA-256`, `SHA-512` on an element). The fetch job now reads both spellings, in `_item_hashes`. Tests picked from #25489.
- **Archives from a file source with `prefer_links` weren't checked.** The check now runs wherever the file came from. An API test covers the same gap for an uploaded archive; the `prefer_links` case has no test of its own.
- **Files and archives read checksums differently.** Both use `_item_hashes`.
- **Tests looked the collection up with `hid=1`**, which breaks with extended metadata. Picked `3832e83a8cd` from `dev`, and used the same helper in the new tests.

Not acted on:

- **A checksum on the collection target itself is dropped** (`src: url`, `elements_from: archive` on the target, not on an element). True, also on `dev`. Fixing it adds fields to the API's request model. Left to the scope evaluation.
- **One failed archive fails the whole collection even with `allow_failed_collections`.** True and not new. Left to the scope evaluation.
- **A failed element called `Failed Dataset` can replace a good one with that name.** It takes a good element with exactly that name and an unnamed URL ending in `/`. Any two elements with the same name already do this.

<details><summary>Full review</summary>

```json
[
  {
    "severity": "P1",
    "category": "api-contract",
    "file": "lib/galaxy/webapps/galaxy/services/tools.py",
    "line": 250,
    "title": "The fetch API silently drops SHA checksum fields",
    "detail": "The schema accepts `SHA-1`, `SHA-256`, and `SHA-512`, but `model_dump(exclude_unset=True)` emits `SHA1`, `SHA256`, and `SHA512`. `replace_request_syntax_sugar` recognizes the hyphenated keys and their lowercase forms. The worker receives no checksum to verify.",
    "failure_scenario": "POST a named collection element with a valid URL and a wrong `SHA-256` value. With `allow_failed_collections` omitted, the fetch still populates the collection and marks the element `ok`.",
    "confidence": "certain"
  },
  {
    "severity": "P1",
    "category": "api-contract",
    "file": "lib/galaxy/schema/fetch_data.py",
    "line": 267,
    "title": "Archive checksums are discarded when the URL is on the collection target",
    "detail": "The API accepts `src`, `url`, and `elements_from` directly on a collection target through `HdcaDataItemsFromTarget`. That model has no checksum fields, so Pydantic discards `hashes` before the worker can read it. The new archive test places the URL inside `elements`, where the checksum field is declared.",
    "failure_scenario": "POST a collection target with `src: \"url\"`, `elements_from: \"archive\"`, `collection_type: \"list\"`, a valid ZIP containing `a.txt`, and a `hashes` entry with a wrong MD5. Galaxy unpacks the ZIP and reports the collection as populated.",
    "confidence": "certain"
  },
  {
    "severity": "P1",
    "category": "correctness",
    "file": "lib/galaxy/tools/data_fetch.py",
    "line": 563,
    "title": "Archive URLs from file sources that prefer links bypass checksum verification",
    "detail": "`_has_src_to_path` returns the local path as soon as the file source reports `prefer_links()`. This return bypasses the checksum loop at line 573. `_decompress_target` ignores the link flag and extracts the returned path.",
    "failure_scenario": "Configure a POSIX file source with `prefer_links: true` and fetch a ZIP from that source as a named archive element with a wrong MD5 in `hashes`. The worker extracts the archive and populates the collection.",
    "confidence": "certain"
  },
  {
    "severity": "P1",
    "category": "correctness",
    "file": "lib/galaxy/tools/data_fetch.py",
    "line": 118,
    "title": "One failed archive element discards its siblings even with `allow_failed_collections`",
    "detail": "Archive downloads and checksum verification run inside the target-wide expansion pass. An exception from any archive skips `_resolve_item_capture_error` and the `allow_failed_collections` check. The worker emits an empty element list and a target-level error, which `collect_dynamic_outputs` turns into a failed collection.",
    "failure_scenario": "Request a `list:list` collection with one valid named subcollection and one named archive element whose URL fails to download. Set `allow_failed_collections: true`. Galaxy marks the entire collection as failed and omits the valid subcollection.",
    "confidence": "certain"
  },
  {
    "severity": "P2",
    "category": "reuse",
    "file": "lib/galaxy/tools/data_fetch.py",
    "line": 573,
    "title": "The archive checksum loop drops the worker's existing inline checksum format",
    "detail": "The new archive loop reads only `hashes`. The previous archive loop accepted inline `MD5` and `SHA-*` keys, and `_resolve_item_with_primary` still handles both representations at lines 279–283. Keeping separate checksum extraction logic makes the same worker request format behave differently for a file and an archive.",
    "failure_scenario": "Pass `data_fetch.py --request` a JSON document containing a valid archive URL with an inline `MD5` set to the wrong value and no `hashes` list. The base revision rejects the archive. This branch extracts it.",
    "confidence": "certain"
  },
  {
    "severity": "P2",
    "category": "correctness",
    "file": "lib/galaxy/tools/data_fetch.py",
    "line": 442,
    "title": "A failed download can replace a successful collection element",
    "detail": "An unnamed failed download whose URL ends in `/` receives the fixed identifier `Failed Dataset`. `CollectionBuilder.add_dataset` stores elements by identifier, so the failed element overwrites any earlier element with that name.",
    "failure_scenario": "Fetch a list with `allow_failed_collections: true`, a successful element explicitly named `Failed Dataset`, and then an unnamed URL ending in `/` that returns HTTP 404. The resulting collection contains only the error element under `Failed Dataset`.",
    "confidence": "certain"
  },
  {
    "severity": "P2",
    "category": "test-reliability",
    "file": "lib/galaxy_test/api/test_dataset_collections.py",
    "line": 868,
    "title": "Three new tests look up a dataset as a collection under extended metadata",
    "detail": "The failed-checksum, deferred-sibling, and failed-download tests use unnamed collection targets and look them up with `hid=1` at lines 868, 884, and 1109. Under extended metadata, the two element datasets get the first HIDs. The lookup helper selects by HID without filtering by content type, then sends the dataset ID to the collections endpoint. The existing collection lookup helper selects by content type.",
    "failure_scenario": "Run the API tests with `GALAXY_CONFIG_OVERRIDE_METADATA_STRATEGY=extended` and `GALAXY_CONFIG_OVERRIDE_OUTPUTS_TO_WORKING_DIRECTORY=true`, as configured for the scheduled workflow. When the dataset and collection IDs differ, the collection lookup returns `History dataset collection association not found` before the tests reach their state assertions.",
    "confidence": "certain"
  }
]
```

</details>
