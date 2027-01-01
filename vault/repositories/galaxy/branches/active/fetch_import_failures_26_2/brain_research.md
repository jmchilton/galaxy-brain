# Brain research

```yaml
documents:
  - path: vault/repositories/galaxy/issues_incubator/incubating/fetch_failed_download_reported_as_success/debrief.md
    why: "What was reproduced and where, choices left to the implementer (partial failure, how to get item states, grid values lost), and what is out of scope."
  - path: vault/repositories/galaxy/issues_incubator/incubating/fetch_failed_download_reported_as_success/proposal.md
    why: "The approach to implement, including unnamed collections, elements_from archives, allow_failed_collections and the POST /api/tools/fetch docstring."
  - path: vault/repositories/galaxy/issues_incubator/incubating/fetch_failed_download_reported_as_success/reproduce_client.patch
    why: "Component tests, made on dev, where the landing page, sample sheet wizard and rule builder report success for an ok job with a failed collection."
    load_when: Writing the Vitest tests.
  - path: vault/repositories/galaxy/issues_incubator/incubating/fetch_failed_download_reported_as_success/reproduce_job_states.py
    why: "API tests against a local server answering 504, showing job, dataset and collection states for each target shape."
    load_when: Writing API tests, or a fake download failure for E2E tests.
  - path: vault/repositories/galaxy/reviews/archived/25258/test_challenges_review.md
    why: "Review of the failed-collection path this builds on: mocked job states hid this bug; sketches the E2E test and warns that history waits pass early."
    load_when: Writing or judging tests.
  - path: vault/repositories/galaxy/reviews/archived/25258/performance_challenges_review.md
    why: "useJobWatcher never disposes its poller after unmount, with a suggested fix; release_26.2 fetch.ts still lacks it, and the rule builder would start using it."
    load_when: Changing fetch.ts or moving RuleCollectionBuilder onto the monitor.
  - path: vault/repositories/galaxy/reviews/archived/25258/initial_review.md
    why: "Two more gaps on the same path: a required input may show another collection after a failed import, and a failed history refresh can unmount the wizard's monitor."
    load_when: Implementing or reviewing what the run form does after a failure.
  - path: vault/research/Component - Data Fetch.md
    why: "Map of the fetch path, client composables and landing flow; stale on fetchComplete, fetchFailed, fetchResponse and output_collections, and silent on failed downloads."
    load_when: Orienting; trust the code over it.
  - path: vault/research/Component - Collection Models.md
    why: "populated_state, populated_state_message and how nested subcollections affect populated."
    load_when: Deciding which loaded items count as failed.
  - path: vault/research/PR 19305 - Implement Sample Sheets.md
    why: Orientation for the wizard steps and the SampleSheetWizard and SampleSheetGrid roles.
    load_when: Keeping typed grid values across a failed import.
  - path: vault/repositories/galaxy/branches/merged/sample_sheet_vue3/test_challenges_debrief.md
    why: "How sample sheet grid component tests were judged (stub only ag-grid-vue, keep the real useAgGrid) and when E2E was preferred."
    load_when: Testing that grid values survive a failure.
  - path: vault/research/Component - UI Error Handling.md
    why: errorMessageAsString and the client's API error patterns, including useJobWatcher's error channels.
    load_when: "Showing reasons, or fixing the dropped error of a refused fetch request if the branch takes it."
  - path: vault/research/Component - E2E Tests - Writing.md
    why: "Selenium/Playwright test classes, smart components and screenshot conventions."
    load_when: Writing E2E tests.
  - path: vault/research/Component - API Tests.md
    why: Populator and wait helpers, including the fetch endpoint ones.
    load_when: Writing an API test.
research_requests: []
```
