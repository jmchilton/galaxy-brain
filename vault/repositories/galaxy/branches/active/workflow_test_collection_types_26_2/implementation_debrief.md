# Implementation debrief

A workflow collection input with no `collection_type` means `list`. Eight tests passed something that a declared type wouldn't accept or map over:

- `test_workflows.py`: `test_workflow_resume_with_mapped_over_collection_input` (`list:list:paired`), `test_change_datatype_collection_map_over` and `test_mapping_and_subcollection_mapping` (`list:paired`).
- `test_workflow_extraction.py` (API): `test_extract_workflows_with_dataset_collections` (`paired`), `test_subcollection_mapping` and `test_subcollection_mapping_by_ids` (`list:paired`).
- `test_workflow_extraction.py` (Selenium): `setup_nested_collection_history` (`list:paired`).
- `nested_over_list_paired_or_unpaired.gxwf.yml`: declared `list:list`, also given `list:list:paired`. Now `list:list:paired_or_unpaired`, which accepts both.

Found with a throwaway static scan comparing declared and supplied types with `accepts` and `can_map_over`, over the Python tests and framework workflow tests (95 inputs). It can't see workflows a test builds dynamically. A rescan finds no mismatches.

The 6 API tests and both framework cases pass. The Selenium helper was not run locally. No independent review, hardening or polish yet.
