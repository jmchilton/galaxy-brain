# Brain research

```yaml
documents:
  - path: vault/repositories/galaxy/issues_incubator/incubating/sample_sheet_repeated_identifiers/debrief.md
    why: "What was reproduced for the upload form and the three numbering styles Galaxy already uses (the upload form's own is `_1`, for pairs)."
  - path: vault/repositories/galaxy/issues_incubator/incubating/sample_sheet_repeated_identifiers/proposal.md
    why: "The proposed approach: number repeated names in a flat list and skip names already taken; notes that 26.2 sends a list in reverse order. The branch takes only the upload form's part."
  - path: vault/repositories/galaxy/issues_incubator/incubating/sample_sheet_repeated_identifiers/reproduce_upload.py
    why: "Browser reproduction of one file lost from a list made by the upload form."
    load_when: Checking the fix in a browser or writing an E2E test.
  - path: vault/research/Component - Collection Creation API.md
    why: "The two creation paths: fetch targets for most uploads, and POST /api/dataset_collections (refuses duplicate names) for data library batches."
    load_when: Implementing or testing buildCollectionElements.
  - path: vault/repositories/galaxy/reviews/archived/24125/index.md
    why: "Client test setup: on Node 25 or later, upload component tests fail on localStorage unless NODE_OPTIONS=--no-experimental-webstorage."
    load_when: Running Vitest.
  - path: vault/repositories/galaxy/issues_incubator/incubating/paired_list_identifier_only_extension/proposal.md
    why: "Separate open naming bug in the same two functions (pairs called `.fastq`, `.fastq_1`); not this branch's to fix."
    load_when: Touching pair naming or the pairing preview.
research_requests: []
```
