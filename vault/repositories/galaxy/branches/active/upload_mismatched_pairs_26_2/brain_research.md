# Brain research

```yaml
documents:
  - path: vault/repositories/galaxy/issues_incubator/incubating/upload_pairs_by_order/debrief.md
    why: "What to reuse (`COMMON_FILTERS`, no second set of marks, as asked in #21855), choices still open for John, and traps: the preview scrolls, library datasets need only the warning, `created_from_basename` changes what CWL and YAML tools see."
  - path: vault/repositories/galaxy/issues_incubator/incubating/upload_pairs_by_order/proposal.md
    why: "The intended behavior: the two messages, how the name check tries all marks and all positions, when it stays silent, and the known misses and false alarms."
    load_when: Implementing or reviewing the name check and its tests.
  - path: vault/repositories/galaxy/branches/active/upload_list_unique_names_26_1/implementation_debrief.md
    why: "The parent branch: `getPairNames`, `buildPairedElements` and the preview as this branch finds them, and its notes on merging into 26.2 (browser test file and selectors, Vue Test Utils 2, reversed list order)."
    load_when: Implementing, writing tests or resolving the merge.
  - path: vault/research/Component - Auto Pairing.md
    why: "`pairing.ts`, the server's twin and their shared YAML spec. Stale on the marks: it omits `Fs` (`_F`/`_R`), which both `COMMON_FILTERS` have; trust the code."
    load_when: Writing the name check.
  - path: vault/repositories/galaxy/issues_incubator/incubating/upload_pairs_by_order/reproduce_pairs.test.ts
    why: "Vitest reproduction of the mismatched pairs from the proposal's table, through the functions that build the request."
    load_when: Writing client tests.
  - path: vault/repositories/galaxy/issues_incubator/incubating/upload_pairs_by_order/test_reproduce_names.py
    why: "API test that sends the form's fetch request and shows the file names are lost without `created_from_basename` and kept with it."
    load_when: Testing the fetch payload.
  - path: vault/research/Component - YAML Tool Runtime.md
    why: "YAML tools take an input's basename from `created_from_basename` before its name, so sending it changes what they see."
    load_when: Reviewing or testing the side effects of `created_from_basename`.
  - path: vault/research/Component - Data Fetch.md
    why: "The `/api/tools/fetch` request schema and how the job handles elements; it doesn't mention `created_from_basename`."
    load_when: Changing the fetch payload.
  - path: vault/research/Component - Collection Creation API.md
    why: "The two ways the form makes a collection: fetch targets for uploads, `POST /api/dataset_collections` for data library batches."
    load_when: Checking that library datasets get the warning too.
  - path: vault/repositories/galaxy/issues_incubator/incubating/paired_list_identifier_only_extension/proposal.md
    why: "Separate open bug in the pair names (`.fastq`, `S`), which mixed pairs often get; not this branch's to fix."
    load_when: Touching pair naming or the preview.
  - path: vault/repositories/galaxy/reviews/archived/24125/index.md
    why: "Client test setup: on Node 25 or later, upload component tests need `NODE_OPTIONS=--no-experimental-webstorage`."
    load_when: Running Vitest.
research_requests:
  - vault/agents/gx_research/todo/client_upload_activity.md
  - vault/agents/gx_research/todo/auto_pairing_marks_update.md
```
