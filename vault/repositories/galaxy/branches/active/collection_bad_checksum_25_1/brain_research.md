# Brain research

```yaml
documents:
  - path: vault/repositories/galaxy/reviews/archived/25258/test_challenges_review.md
    why: A failed fetch leaves the job ok and only marks the collection failed (with the code path); the import wizard reports success, and history waits can pass tests early.
    load_when: Writing the API tests or judging what a user sees after the collection fails.
  - path: vault/research/Component - Data Fetch.md
    why: Map of the fetch path from /api/tools/fetch to data_fetch.py and its tests; says nothing about element errors or allow_failed_collections.
    load_when: Orienting in data_fetch.py.
  - path: vault/research/Component - Collection Models.md
    why: populated_state, populated_state_message, handle_population_failed, and how nested subcollections affect the populated property.
    load_when: Asserting states for list and list:paired.
  - path: vault/research/Component - Job Completion Lifecycle.md
    why: How finish() runs discovery, sets dataset states, and imports outputs under extended metadata, which also goes through _populate_elements.
    load_when: Reviewing the _populate_elements change for tool-discovered outputs.
  - path: vault/research/Component - API Tests.md
    why: Populator and wait helpers, including the fetch endpoint ones.
    load_when: Writing tests in test_dataset_collections.py.
research_requests:
  - vault/agents/gx_research/todo/data_fetch_outputs_and_failures.md
```
