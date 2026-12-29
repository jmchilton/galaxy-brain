# Tasks

```gb-tasks
- prompt: Review the four review-response commits on workbook_blank_rows_26_2 in the differential review.
  agent_dir: gx_branches
  kind: human
  link: https://github.com/galaxyproject/galaxy/pull/25538
  record: galaxy/branches/workbook_blank_rows_26_2
  description: |
    🙇 mvdbeek's review of #25538: all four points fixed and pushed, replies posted.
- prompt: Review the rebase and test removals on workbook_wide_sheets_26_2 in the differential review.
  agent_dir: gx_branches
  kind: human
  link: https://github.com/galaxyproject/galaxy/pull/25539
  record: galaxy/branches/workbook_wide_sheets_26_2
  description: |
    🙇 mvdbeek's review of #25539: memory test and overlapping tests dropped, rebased on the merged #25538, reply posted.
- prompt: Review the three review-response commits on workbook_numeric_cells_26_2 in the differential review.
  agent_dir: gx_branches
  kind: human
  link: https://github.com/galaxyproject/galaxy/pull/25540
  record: galaxy/branches/workbook_numeric_cells_26_2
  description: |
    🙇 mvdbeek's review of #25540: all four points fixed, rebased on the merged #25538 and pushed, replies posted.
- prompt: Review the rebase and four review-response commits on selenium_standalone_package in the differential review.
  agent_dir: gx_branches
  kind: human
  link: https://github.com/galaxyproject/galaxy/pull/25559
  record: galaxy/branches/selenium_standalone_package
  description: |
    🙇 mvdbeek's review of #25559: all four points fixed, rebased on dev and pushed, replies posted.
- prompt: De-conflict branch vitest_readability. BRANCH_DIRECTORY is vault/repositories/galaxy/branches/active/vitest_readability/. Rebase it onto its actual base branch (`parent_branch` when present, otherwise `upstream_base_branch`, per ../_shared/REPOSITORY_BRANCHES.md), reconciling any disagreement with the PR's `baseRefName` first. Resolve mechanical and clear conflicts, and stop and ask me about substantial ones. Force-push with `--force-with-lease` to the `jmchilton` fork, update the SHA in the branch record and queue, and take a `revision` snapshot per ../_shared/PROCESS_DIFFERENTIAL_REVIEW_SNAPSHOT.md.
  agent_dir: gx_branches
  link: https://github.com/galaxyproject/galaxy/pull/24038
  record: galaxy/branches/vitest_readability
  profile: Sonnet (high)
  description: |
    🔀 Rewrites client tests for readability, shared fixtures and stronger assertions. Conflicts: 7 test files (DatasetView, HistoryDatasetDisplay, SelectionDialog, Editor Index, WorkflowList, historyStore, ...)
  status: recommended
  suggested_by: gx_branches/SUGGESTED_TASKS.md#De-conflict Branches
- prompt: De-conflict branch fix_copied_datasets. BRANCH_DIRECTORY is vault/repositories/galaxy/branches/active/fix_copied_datasets/. Rebase it onto its actual base branch (`parent_branch` when present, otherwise `upstream_base_branch`, per ../_shared/REPOSITORY_BRANCHES.md), reconciling any disagreement with the PR's `baseRefName` first. Resolve mechanical and clear conflicts, and stop and ask me about substantial ones. Force-push with `--force-with-lease` to the `jmchilton` fork, update the SHA in the branch record and queue, and take a `revision` snapshot per ../_shared/PROCESS_DIFFERENTIAL_REVIEW_SNAPSHOT.md.
  agent_dir: gx_branches
  link: https://github.com/galaxyproject/galaxy/pull/21806
  record: galaxy/branches/fix_copied_datasets
  profile: Sonnet (high)
  description: |
    🔀 Fixes workflow extraction for datasets copied across histories. Conflicts: extract.py, test_workflow_extraction.py, test_extract_summary.py
  status: recommended
  suggested_by: gx_branches/SUGGESTED_TASKS.md#De-conflict Branches
- prompt: De-conflict branch collection_restructure_panel. BRANCH_DIRECTORY is vault/repositories/galaxy/branches/active/collection_restructure_panel/. Rebase it onto its actual base branch (`parent_branch` when present, otherwise `upstream_base_branch`, per ../_shared/REPOSITORY_BRANCHES.md), reconciling any disagreement with the PR's `baseRefName` first. Resolve mechanical and clear conflicts, and stop and ask me about substantial ones. Force-push with `--force-with-lease` to the `jmchilton` fork, update the SHA in the branch record and queue, and take a `revision` snapshot per ../_shared/PROCESS_DIFFERENTIAL_REVIEW_SNAPSHOT.md.
  agent_dir: gx_branches
  link: https://github.com/galaxyproject/galaxy/pull/12238
  record: galaxy/branches/collection_restructure_panel
  profile: Sonnet (high)
  description: |
    🔀 Adds a panel for transforming dataset collection layouts. Conflicts: DscMenu.vue, DscUI.vue, debugging_galaxy.md, debugging_tests.md
  status: recommended
  suggested_by: gx_branches/SUGGESTED_TASKS.md#De-conflict Branches
- prompt: De-conflict branch pulsar-mq-pull. BRANCH_DIRECTORY is vault/repositories/galaxy/branches/active/pulsar-mq-pull/. Rebase it onto its actual base branch (`parent_branch` when present, otherwise `upstream_base_branch`, per ../_shared/REPOSITORY_BRANCHES.md), reconciling any disagreement with the PR's `baseRefName` first. Resolve mechanical and clear conflicts, and stop and ask me about substantial ones. Force-push with `--force-with-lease` to the `jmchilton` fork, update the SHA in the branch record and queue, and take a `revision` snapshot per ../_shared/PROCESS_DIFFERENTIAL_REVIEW_SNAPSHOT.md.
  agent_dir: gx_branches
  link: https://github.com/galaxyproject/galaxy/pull/9911
  record: galaxy/branches/pulsar-mq-pull
  profile: Sonnet (high)
  description: |
    🔀 Polls for Pulsar MQ jobs missed by normal event handling. Conflicts: jobs/__init__.py, runners/__init__.py, runners/pulsar.py
  status: recommended
  suggested_by: gx_branches/SUGGESTED_TASKS.md#De-conflict Branches
- prompt: Run ./POLISH_BRANCH.md vitest_real_api_calls
  agent_dir: gx_branches
  record: galaxy/branches/vitest_real_api_calls
  description: |
    ✨ Records real Galaxy API responses for client tests, starting with history and quota usage.
  status: recommended
  suggested_by: gx_branches/SUGGESTED_TASKS.md#Polish Branches
- prompt: Run ./POLISH_BRANCH.md issue_24178_subworkflow_step_params_export
  agent_dir: gx_branches
  record: galaxy/branches/issue_24178_subworkflow_step_params_export
  description: |
    ✨ Exports subworkflow step params as `<index>|name`; unknown/malformed keys 400; shared step-param row resolver (#24178).
  status: recommended
  suggested_by: gx_branches/SUGGESTED_TASKS.md#Polish Branches
- prompt: Run ./POLISH_BRANCH.md issue_24175_imported_invocation_step_params
  agent_dir: gx_branches
  record: galaxy/branches/issue_24175_imported_invocation_step_params
  description: |
    ✨ Re-keys step params on invocation import so Rerun of imported runs works (#24175). Stacked on `issue_24178_subworkflow_step_params_export`.
  status: recommended
  suggested_by: gx_branches/SUGGESTED_TASKS.md#Polish Branches
- prompt: Run ./POLISH_BRANCH.md workflow_step_parameter_overrides
  agent_dir: gx_branches
  record: galaxy/branches/workflow_step_parameter_overrides
  description: |
    ✨ Nested `step_parameter_overrides` run field; run-form picker with pop-out workflow view (#24454).
  status: recommended
  suggested_by: gx_branches/SUGGESTED_TASKS.md#Polish Branches
- prompt: Run ./POLISH_BRANCH.md vitest_story_foundation
  agent_dir: gx_branches
  record: galaxy/branches/vitest_story_foundation
  description: |
    ✨ Client test readability guidance, Storybook stories/plays/a11y infra, two examples and blocking browser CI.
  status: recommended
  suggested_by: gx_branches/SUGGESTED_TASKS.md#Polish Branches
- prompt: Run ./POLISH_BRANCH.md deployment_test_docs_decorators_26_2
  agent_dir: gx_branches
  record: galaxy/branches/deployment_test_docs_decorators_26_2
  description: |
    ✨ Documents deployment tests and adds a decorator audit skill. Stacked on `deployment_test_fixes_26_2`.
  status: recommended
  suggested_by: gx_branches/SUGGESTED_TASKS.md#Polish Branches
- prompt: Run ./POLISH_BRANCH.md issue_23902_qualified_output_references
  agent_dir: gx_branches
  record: galaxy/branches/issue_23902_qualified_output_references
  description: |
    ✨ From 26.2, unqualified `format_source`/`metadata_source` fail tool load; runtime skips legacy aliases (fixes #23902).
  status: recommended
  suggested_by: gx_branches/SUGGESTED_TASKS.md#Polish Branches
- prompt: Run ./POLISH_BRANCH.md resubmit_static_chain_test_26.1
  agent_dir: gx_branches
  record: galaxy/branches/resubmit_static_chain_test_26.1
  description: |
    ✨ Tests repeated resubmission through static destinations with per-hop environment values.
  status: recommended
  suggested_by: gx_branches/SUGGESTED_TASKS.md#Polish Branches
- prompt: Run ./POLISH_BRANCH.md api_gotchas
  agent_dir: gx_branches
  record: galaxy/branches/api_gotchas
  description: |
    ✨ Documents API client best practices for external projects, plus a review rubric for API-driven work.
  status: recommended
  suggested_by: gx_branches/SUGGESTED_TASKS.md#Polish Branches
- prompt: Run ./POLISH_BRANCH.md selenium_workflow_preview_import_26.2
  agent_dir: gx_branches
  record: galaxy/branches/selenium_workflow_preview_import_26.2
  description: |
    ✨ Public workflow preview/Run/Import tests + TRS launch-link auto-import and version-alias fixes. Base `release_26.2`.
  status: recommended
  suggested_by: gx_branches/SUGGESTED_TASKS.md#Polish Branches
- prompt: Run ./POLISH_BRANCH.md issue_24303_collection_type_prefix_26.2
  agent_dir: gx_branches
  record: galaxy/branches/issue_24303_collection_type_prefix_26.2
  description: |
    ✨ `type_prefix` on `type_source` tool output collections + Nest 1.1.0 replacing #24190 (#24303). Decisions: #24190 fate, PR split.
  status: recommended
  suggested_by: gx_branches/SUGGESTED_TASKS.md#Polish Branches
- prompt: Run ./POLISH_BRANCH.md selenium_apply_rules_nest_menus
  agent_dir: gx_branches
  record: galaxy/branches/selenium_apply_rules_nest_menus
  description: |
    ✨ E2E test for Apply rules through the rule builder menus; single-column rule builder helpers. Base `release_26.2`.
  status: recommended
  suggested_by: gx_branches/SUGGESTED_TASKS.md#Polish Branches
- prompt: Run ./POLISH_BRANCH.md converted_dataset_lookup_via_manager_26.0
  agent_dir: gx_branches
  record: galaxy/branches/converted_dataset_lookup_via_manager_26.0
  description: |
    ✨ Existing implicit conversions looked up via `DatasetAssociationManager.get_accessible_converted`. Polish paused, awaiting John's decisions.
  status: recommended
  suggested_by: gx_branches/SUGGESTED_TASKS.md#Polish Branches
- prompt: Run ./POLISH_BRANCH.md harden_url_abstractions_25.1
  agent_dir: gx_branches
  record: galaxy/branches/harden_url_abstractions_25.1
  description: |
    ✨ `validate_non_local` reads schemes/hosts like requests/urllib; every hop of http file source, TRS servers and remote ZIP validated. Fork CI green.
  status: recommended
  suggested_by: gx_branches/SUGGESTED_TASKS.md#Polish Branches
- prompt: De-conflict branch subworkflow_mapping. BRANCH_DIRECTORY is vault/repositories/galaxy/branches/active/subworkflow_mapping/. Rebase it onto its actual base branch (`parent_branch` when present, otherwise `upstream_base_branch`, per ../_shared/REPOSITORY_BRANCHES.md), reconciling any disagreement with the PR's `baseRefName` first. Resolve mechanical and clear conflicts, and stop and ask me about substantial ones. Force-push with `--force-with-lease` to the `jmchilton` fork, update the SHA in the branch record and queue, and take a `revision` snapshot per ../_shared/PROCESS_DIFFERENTIAL_REVIEW_SNAPSHOT.md.
  agent_dir: gx_branches
  link: https://github.com/galaxyproject/galaxy/pull/23676
  record: galaxy/branches/subworkflow_mapping
  profile: Sonnet (high)
  description: |
    🔀 Brings subworkflow mapping inline between the workflow editor and the backend. Conflicts: see PR.
  status: recommended
  suggested_by: gx_branches/SUGGESTED_TASKS.md#De-conflict Branches
- prompt: De-conflict branch vitest_story_play. BRANCH_DIRECTORY is vault/repositories/galaxy/branches/active/vitest_story_play/. Rebase it onto its actual base branch (`parent_branch` when present, otherwise `upstream_base_branch`, per ../_shared/REPOSITORY_BRANCHES.md), reconciling any disagreement with the PR's `baseRefName` first. Resolve mechanical and clear conflicts, and stop and ask me about substantial ones. Force-push with `--force-with-lease` to the `jmchilton` fork, update the SHA in the branch record and queue, and take a `revision` snapshot per ../_shared/PROCESS_DIFFERENTIAL_REVIEW_SNAPSHOT.md.
  agent_dir: gx_branches
  link: https://github.com/galaxyproject/galaxy/pull/24300
  record: galaxy/branches/vitest_story_play
  profile: Sonnet (high)
  description: |
    🔀 Storybook stories, browser plays and accessibility checks for richer client-test review. Keep draft RFC per John. Conflicts: see PR.
  status: recommended
  suggested_by: gx_branches/SUGGESTED_TASKS.md#De-conflict Branches
- prompt: "Respond to mvdbeek's review of galaxyproject/galaxy#25559 (branch selenium_standalone_package) per ../_shared/RESPOND_TO_REVIEW.md. BRANCH_DIRECTORY is vault/repositories/galaxy/branches/active/selenium_standalone_package/."
  agent_dir: gx_branches
  link: https://github.com/galaxyproject/galaxy/pull/25559
  record: galaxy/branches/selenium_standalone_package
  profile: Opus (low)
  description: |
    🙇 Makes `galaxy.selenium` usable outside the test suite; every UI context can upload. Review: nothing blocking; two uploaded-hid edge cases, a `galaxy_url` leading slash, `DriverWrapper` has no `upload_context`.
  status: recommended
  suggested_by: gx_branches/SUGGESTED_TASKS.md#Respond to Review (deferential)
- prompt: "Close galaxyproject/galaxy#24786 (branch issue_24174_invocation_rerun_lineage). First read any comments or reviews posted after John's 2026-12-29 comment; if someone wants it merged, needs it, or asked John a question, stop and show me instead. Otherwise close it without a comment, keep the fork branch, and move the entry to `branches_need_decision` per ../_shared/MY_BRANCHES_INDEX.md, noting that it waits for a feature that needs rerun lineage."
  agent_dir: gx_branches
  link: https://github.com/galaxyproject/galaxy/pull/24786
  record: galaxy/branches/issue_24174_invocation_rerun_lineage
  profile: Opus (low)
  description: |
    ⏳ Close the invocation rerun lineage PR, a week after John's comment that it won't merge in the abstract.
  status: recommended
  snoozed_until: 2027-01-05
- prompt: "Respond to davelopez's review of galaxyproject/galaxy#24211 (branch issue_24093_batch_element_labels_26.1) per ../_shared/RESPOND_TO_REVIEW.md. BRANCH_DIRECTORY is vault/repositories/galaxy/branches/active/issue_24093_batch_element_labels_26.1/."
  agent_dir: gx_branches
  link: https://github.com/galaxyproject/galaxy/pull/24211
  record: galaxy/branches/issue_24093_batch_element_labels_26.1
  profile: Opus (low)
  description: |
    🙇 Labels every tool-form batch value, including dropped hidden collection elements (#24093). Review: approved; optional notes on a stale PR description and a follow-up issue.
  status: recommended
  suggested_by: gx_branches/SUGGESTED_TASKS.md#Respond to Review (deferential)
- prompt: De-conflict branch selenium_standalone_package. BRANCH_DIRECTORY is vault/repositories/galaxy/branches/active/selenium_standalone_package/. Rebase it onto its actual base branch (`parent_branch` when present, otherwise `upstream_base_branch`, per ../_shared/REPOSITORY_BRANCHES.md), reconciling any disagreement with the PR's `baseRefName` first. Resolve mechanical and clear conflicts, and stop and ask me about substantial ones. Force-push with `--force-with-lease` to the `jmchilton` fork, update the SHA in the branch record and queue, and take a `revision` snapshot per ../_shared/PROCESS_DIFFERENTIAL_REVIEW_SNAPSHOT.md.
  agent_dir: gx_branches
  link: https://github.com/galaxyproject/galaxy/pull/25559
  record: galaxy/branches/selenium_standalone_package
  profile: Sonnet (high)
  description: |
    🔀 Makes `galaxy.selenium` usable outside the test suite; every UI context can upload. Conflicts: upload_activity_helpers.py
  status: recommended
  priority: high
  suggested_by: gx_branches/SUGGESTED_TASKS.md#De-conflict Branches
- prompt: De-conflict branch selenium_stories_core. BRANCH_DIRECTORY is vault/repositories/galaxy/branches/active/selenium_stories_core/. Rebase it onto its actual base branch (`parent_branch` when present, otherwise `upstream_base_branch`, per ../_shared/REPOSITORY_BRANCHES.md), reconciling any disagreement with the PR's `baseRefName` first. Resolve mechanical and clear conflicts, and stop and ask me about substantial ones. Force-push with `--force-with-lease` to the `jmchilton` fork, update the SHA in the branch record and queue, and take a `revision` snapshot per ../_shared/PROCESS_DIFFERENTIAL_REVIEW_SNAPSHOT.md.
  agent_dir: gx_branches
  link: https://github.com/galaxyproject/galaxy/pull/24137
  record: galaxy/branches/selenium_stories_core
  profile: Sonnet (high)
  description: |
    🔀 Writes Selenium and Playwright screenshots as Markdown, HTML and PDF stories; narrates tours. Conflicts: galaxy_test/selenium/framework.py
  status: recommended
  priority: high
  suggested_by: gx_branches/SUGGESTED_TASKS.md#De-conflict Branches
- prompt: De-conflict branch htcondor_pulsar. BRANCH_DIRECTORY is vault/repositories/galaxy/branches/active/htcondor_pulsar/. Rebase it onto its actual base branch (`parent_branch` when present, otherwise `upstream_base_branch`, per ../_shared/REPOSITORY_BRANCHES.md), reconciling any disagreement with the PR's `baseRefName` first. Resolve mechanical and clear conflicts, and stop and ask me about substantial ones. Force-push with `--force-with-lease` to the `jmchilton` fork, update the SHA in the branch record and queue, and take a `revision` snapshot per ../_shared/PROCESS_DIFFERENTIAL_REVIEW_SNAPSHOT.md.
  agent_dir: gx_branches
  link: https://github.com/galaxyproject/galaxy/pull/23326
  record: galaxy/branches/htcondor_pulsar
  profile: Sonnet (high)
  description: |
    🔀 Shares HTCondor mechanics with Pulsar and bounds held-job handling. Conflicts: doc/source/lib/galaxy.jobs.runners.util.condor.rst
  status: recommended
  suggested_by: gx_branches/SUGGESTED_TASKS.md#De-conflict Branches
- prompt: Run ./POLISH_BRANCH.md tes_task_state_polling
  agent_dir: gx_branches
  record: galaxy/branches/tes_task_state_polling
  description: |
    ✨ Pulsar TES runner fails jobs whose TES task dies before Pulsar reports; cancelling an ended task counts as done. Base `release_26.2`.
  status: recommended
  suggested_by: gx_branches/SUGGESTED_TASKS.md#Polish Branches
- prompt: Run ./POLISH_BRANCH.md wes_api_fixes_26_0
  agent_dir: gx_branches
  record: galaxy/branches/wes_api_fixes_26_0
  description: |
    ✨ WES fixes: boolean `use_cached_job`, anonymous 403, idempotent cancel, no leftovers, null outputs, spec paging. Base `release_26.0`.
  status: recommended
  suggested_by: gx_branches/SUGGESTED_TASKS.md#Polish Branches
- prompt: Run ./POLISH_BRANCH.md workflow_test_collection_types_26_2
  agent_dir: gx_branches
  record: galaxy/branches/workflow_test_collection_types_26_2
  description: |
    ✨ Tests declare the collection types they pass to workflow inputs. Base `release_26.2`. Not hardened yet.
  status: recommended
  suggested_by: gx_branches/SUGGESTED_TASKS.md#Polish Branches
```
