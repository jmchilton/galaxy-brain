Run via gpt-6.2-sol at high effort.

# Codex review debrief, round 2

Codex reviewed `f5f3fed6001` and gave seven findings. None is a regression. One is fixed at `cc91758a7e7`, three went to the scope evaluation, and three were left. It read the code and ran nothing, because its sandbox didn't start.

Fixed:

- **An empty SHA value is ignored.** The request is now dumped by alias, so an empty SHA value reaches `hashes` like any other. From reading, not tested.

Not acted on, passed to the scope evaluation:

- **An uploaded file with an uploaded `extra_files` archive fails.** `replace_file_srcs` in `actions/upload.py` doesn't look inside an item that is itself an upload. Not new.
- **`extra_files` can't come from a URL or a path.** The request model has no field for either. Not new.
- **An archive unpacked into a history leaves an extra empty dataset.** Galaxy creates one dataset for the archive in advance and nothing fills it. Not new.

Not acted on, left:

- **An unnamed URL ending in `/` gives an element without a name.** This happens for a good file too, so it isn't about checksums.
- **A folder that can't be read becomes an empty subcollection.** Not about checksums, and not new.
- **The multipart version of the API schema shows `allow_failed_collections` as `unknown`.** Every field of that form does.

<details><summary>Full review</summary>

```json
{
  "coverage": {
    "files_reviewed": [
      "client/src/api/schema/schema.ts",
      "lib/galaxy/job_execution/output_collect.py",
      "lib/galaxy/jobs/__init__.py",
      "lib/galaxy/metadata/set_metadata.py",
      "lib/galaxy/model/dataset_collections/builder.py",
      "lib/galaxy/model/store/discover.py",
      "lib/galaxy/objectstore/__init__.py",
      "lib/galaxy/schema/fetch_data.py",
      "lib/galaxy/schema/library_contents.py",
      "lib/galaxy/tool_util/provided_metadata.py",
      "lib/galaxy/tools/actions/upload.py",
      "lib/galaxy/tools/actions/upload_common.py",
      "lib/galaxy/tools/data_fetch.py",
      "lib/galaxy/tools/data_fetch.xml",
      "lib/galaxy/util/compression_utils.py",
      "lib/galaxy/util/hash_util.py",
      "lib/galaxy/webapps/galaxy/api/__init__.py",
      "lib/galaxy/webapps/galaxy/api/tools.py",
      "lib/galaxy/webapps/galaxy/services/_fetch_util.py",
      "lib/galaxy/webapps/galaxy/services/library_contents.py",
      "lib/galaxy/webapps/galaxy/services/tools.py",
      "lib/galaxy_test/api/test_dataset_collections.py",
      "lib/galaxy_test/api/test_libraries.py",
      "lib/galaxy_test/api/test_tools_upload.py",
      "lib/galaxy_test/base/populators.py"
    ],
    "notes": "Reviewed all seven changed files in the matching GitHub branch at f5f3fed60014f405e7c2fcf02c0a21d7e4af0c4c, compared with its release_25.1 merge base a8120bf2f917cc38079bc96ce483363a5faa72dd. The local sandbox failed to start and the escalation request failed, so I could not verify the local HEAD or run tests."
  },
  "findings": [
    {
      "severity": "P1",
      "category": "correctness",
      "file": "lib/galaxy/tools/actions/upload.py",
      "line": 122,
      "title": "Uploading a primary file leaves its uploaded extra-files archive unresolved",
      "detail": "The multipart file replacement walks child values only in the `else` branch. After replacing a primary `src: files`, it skips the nested `extra_files` object. The fetch job then tries to expand that object with `src: files` still present, and `_has_src_to_path` asserts that the source is a path.",
      "failure_scenario": "Post a multipart collection request with an uploaded primary file and an uploaded `extra_files` ZIP with a correct MD5. The element goes into error with an assertion failure before the extra-file checksum is checked. With `allow_failed_collections` omitted, the entire collection fails.",
      "confidence": "certain"
    },
    {
      "severity": "P1",
      "category": "api-contract",
      "file": "lib/galaxy/schema/fetch_data.py",
      "line": 126,
      "title": "The extra-files schema drops the location of URL and path archives",
      "detail": "`ExtraFiles` accepts the `url` and `path` source types but declares neither location field. The request model discards those fields before normalization. `ItemsFromModel` already models both locations for archive targets, while `ExtraFiles` shares only the checksum fields.",
      "failure_scenario": "Submit a pasted dataset with `extra_files` containing `src: url`, a valid ZIP URL, `items_from: archive`, and its correct SHA-256. The API rejects the request with `src specified as 'url' but 'url' not specified`, so the archive never reaches checksum validation.",
      "confidence": "certain"
    },
    {
      "severity": "P1",
      "category": "correctness",
      "file": "lib/galaxy/tools/actions/upload.py",
      "line": 150,
      "title": "A successfully expanded archive leaves an extra empty history dataset",
      "detail": "HDA setup precreates an output for every top-level item, including items with `elements_from`. Successful expansion makes that item a container, and `persist_hdas` descends into its children without consuming the container's `object_id`. The precreated archive output receives none of the extracted data.",
      "failure_scenario": "Fetch a corrupt `bad.zip` and a valid `good.zip` containing `sample.txt` as two archive items in one `hdas` target. The history receives the error dataset for `bad.zip` and the extracted `sample.txt`, plus an extra precreated `good.zip` dataset with no imported content.",
      "confidence": "certain"
    },
    {
      "severity": "P2",
      "category": "correctness",
      "file": "lib/galaxy/tools/data_fetch.py",
      "line": 418,
      "title": "A checksum failure can still produce an empty collection element identifier",
      "detail": "Checksum failures return through `_resolve_item_with_primary`, so they skip the fallback naming in `_resolve_item_capture_error`. For a URL ending in `/`, `_has_src_to_path` supplies an empty name. Discovery uses it as the element identifier, and the collection builder asserts that the identifier is nonempty.",
      "failure_scenario": "Fetch a list containing a good sibling and an unnamed URL ending in `/` that returns HTTP 200 with bytes that fail the supplied MD5. With `allow_failed_collections: true`, collection population raises instead of keeping the sibling and an error element.",
      "confidence": "certain"
    },
    {
      "severity": "P2",
      "category": "correctness",
      "file": "lib/galaxy/tools/data_fetch.py",
      "line": 600,
      "title": "An explicitly empty SHA checksum is silently ignored",
      "detail": "The server normalizer preserves supplied checksum values when they are non-null, but it misses the unhyphenated SHA keys produced by the request model. The job's second normalization path handles those keys with a truthiness check, which drops an empty string.",
      "failure_scenario": "Fetch a valid file with `\"SHA-256\": \"\"`. Galaxy imports it successfully without checking or recording the supplied checksum. The same empty digest in a `hashes` entry fails validation.",
      "confidence": "certain"
    },
    {
      "severity": "P2",
      "category": "correctness",
      "file": "lib/galaxy/tools/data_fetch.py",
      "line": 509,
      "title": "An unreadable subdirectory is imported as an empty subcollection",
      "detail": "`_directory_to_items` adds directories to the element tree before descending. Its `os.walk` call has no `onerror` callback, so a failed descent leaves the corresponding element list empty. The expansion handler sees a nonempty outer list and records success.",
      "failure_scenario": "Fetch a directory into a `list:list` collection with `allow_failed_collections: true`. Give the fetch worker access to one child directory and deny it access to another. The collection is populated with an empty subcollection for the unreadable directory instead of failing with an expansion error.",
      "confidence": "certain"
    },
    {
      "severity": "P2",
      "category": "api-contract",
      "file": "client/src/api/schema/schema.ts",
      "line": 7056,
      "title": "The multipart API schema omits the type and behavior of allow_failed_collections",
      "detail": "`as_form` copies field defaults without carrying over the annotation or description. The generated multipart contract exposes `allow_failed_collections` as `unknown` and drops the behavior documented for JSON requests.",
      "failure_scenario": "Inspect the multipart `/api/tools/fetch` operation in OpenAPI. The field has neither a boolean type nor a description, so the generated TypeScript contract accepts values such as `\"sometimes\"` that the endpoint rejects.",
      "confidence": "certain"
    }
  ]
}
```

</details>
