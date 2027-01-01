# Component - Data Fetch

Update [[Component - Data Fetch]] with what happens to a fetch job's results, from `galaxy.json` to dataset and collection states. Cover how `data_fetch.py` reports a failure (raised per element into `failed_elements`, an element's own `error_message`, a target-level `error_message`) and what `allow_failed_collections` changes; how each is applied by `lib/galaxy/job_execution/output_collect.py` and `lib/galaxy/model/store/discover.py` for `hdas`, `hdca` and library destinations (element `state` and `info`, `populated_state`, job state); where the directory and extended metadata strategies (`persist_target_to_export_store`) differ; hash validation and which failures the UI shows. Leave out the request schema, client and landing sections the note already covers.

## Why

The note stops at "writes `galaxy.json`" and only says hashes are validated "if provided". A wrong checksum leaving a collection `ok`, and a failed download leaving the job `ok`, both had to be traced through the code.

## Requested by

- vault/repositories/galaxy/branches/active/collection_bad_checksum_25_1: how element errors become dataset and collection states.
