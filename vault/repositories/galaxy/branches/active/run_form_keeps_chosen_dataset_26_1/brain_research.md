# Brain research

```yaml
documents:
  - path: vault/repositories/galaxy/issues_incubator/incubating/run_form_chosen_dataset_replaced/debrief.md
    why: Failing cases per release, John's open choices, implementer traps (server initial values look like choices, no emit during the lookup) and open PRs on the same files.
  - path: vault/repositories/galaxy/issues_incubator/incubating/run_form_chosen_dataset_replaced/proposal.md
    why: Intended behavior and causes, including lookup by ID in both run forms, deleted, failed, hidden and other-history datasets, and pinned in tool steps.
  - path: vault/repositories/galaxy/branches/active/run_form_repeated_datasets_26_2/scope_evaluation.md
    why: Scopes 2, 4 and 5 cover what a chosen-dataset branch has to handle, the converted-ID case and get_initial_value naming collections the input doesn't offer.
  - path: vault/repositories/galaxy/branches/merged/issue_24221_paged_map_over_options_26.1/implementation_debrief.md
    why: Option identity and merging in this base (findDataOption, itemUniqueKey with map_over_type, mergeDataOptions), which a kept or looked-up choice must follow.
    load_when: Matching the looked-up item to options or editing FormData.vue and WorkflowRunDefaultStep.vue.
  - path: vault/repositories/galaxy/issues_incubator/incubating/run_form_chosen_dataset_replaced/reproduce_browser.py
    why: Browser scenarios for every row of the issue, for checking the fix against a server; results.json beside it has the outcomes without the fix.
    load_when: Writing E2E tests or verifying the fix.
  - path: vault/repositories/galaxy/issues/queued/24219/debrief.md
    why: Traces how the tool form loses a choice on refresh, what the server pins and carries, why a dragged item survives, and how keep entries of one collection collide.
    load_when: Handling collections, keepOptions or the server-pins-the-choice alternative.
  - path: vault/repositories/galaxy/branches/active/run_form_repeated_datasets_26_2/implementation_debrief.md
    why: Unmerged 26.2 branch that adds default_to_first_option for data inputs to FormData.vue, with its merge conflicts listed.
    load_when: Editing the first-option fallback or merging forward.
  - path: vault/repositories/galaxy/branches/active/fetch_import_failures_26_2/pr_description.md
    why: Unmerged 26.2 branch that also changes FormData.vue, dropping a failed collection as the value and blocking the first-option fallback.
    load_when: Editing the first-option fallback or merging forward.
  - path: vault/repositories/galaxy/branches/active/issue_24219_pin_offpage_collections_26.1/index.md
    why: Unmerged 26.1 server fix that pins off-page collections in build responses, which the expanded form's tool steps would receive once they take pinned.
    load_when: Tool steps in the expanded form, or a server-side approach.
  - path: vault/research/Component - Implicit Dataset Conversion.md
    why: How options group by HID, prefer an existing conversion and label offered ones "(as ext)", which is why a converted choice changes ID.
    load_when: The converted-dataset choice.
  - path: vault/research/Component - E2E Tests - Writing.md
    why: Selenium/Playwright test classes, populators and smart component conventions.
    load_when: Writing browser tests.
  - path: vault/projects/workflow_applications/RERUN_UX.md
    why: Map of the two run forms, rerun route, run data and submit payloads; written for another feature and partly describes unmerged work.
    load_when: Finding your way through the run forms.
  - path: vault/repositories/galaxy/branches/active/issue_24176_rerun_full_form_prefill/index.md
    why: The expanded form ignores rerun values without this unmerged dev branch, so a kept rerun choice holds only for the simple form here.
    load_when: Testing or reviewing reruns.
  - path: vault/repositories/galaxy/branches/active/issue_20900_invocation_validation/index.md
    why: Open dev PR 25546 changes how the simple form converts recorded and landing values.
    load_when: Landing and rerun values, or merging forward to dev.
  - path: vault/repositories/galaxy/reviews/archived/24986/initial_review.md
    why: On dev, inputs with a default file start empty with a "Use default file" option, which the lookup must not disturb when merged forward.
    load_when: Merging forward to dev.
research_requests:
  - vault/agents/gx_research/todo/workflow_run_form.md
```
