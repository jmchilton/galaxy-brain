# Component - Upload Activity Client

Cover the client's Upload activity (`client/src/components/Panels/Upload/`, `client/src/composables/upload/`, `client/src/utils/upload.ts`), the only upload form from 26.2 on: the method registry and the per-method tables and their sorting, upload items and staging, `CollectionCreationConfig.vue`, how items become a `/api/tools/fetch` request (order of elements and files, names, collection targets), the separate path for data library datasets through `POST /api/dataset_collections`, submission and progress, and which unit and E2E tests cover each. Say what differs between `release_26.1`, `release_26.2` and `dev`. Leave out the fetch job and request schema ([[Component - Data Fetch]]), the pairing algorithm ([[Component - Auto Pairing]]) and the E2E helper API (`e2e_tests_upload_activity_helpers.md`).

## Why

No note covers this form's client code; `Component - Data Fetch` describes only the request and `useFetchJobMonitor`. Several branches have traced how table rows become a request and a collection by reading the code.

## Requested by

- vault/repositories/galaxy/branches/active/upload_mismatched_pairs_26_2/brain_research.md: how the order and names of table rows reach the pairing preview, the fetch request and the library path.
