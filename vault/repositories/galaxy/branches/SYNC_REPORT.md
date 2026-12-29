# Galaxy sync report

2026-12-29, agent dir `vault/agents/gx_branches`.

## Merged (28)

Entries removed, records moved to `merged/`, links updated.

- #24228 `issue_24221_paged_map_over_options_26.1` → `release_26.1`, 2026-11-25
- #24302 `issue_23978_parameter_tools_xsd` → `dev`, 2026-12-02
- #24307 `issue_24173_invocation_selection_urls` → `dev`, 2026-12-07
- #24349 `issue_24328_data_table_mismatch_26.1` → `release_26.1`, 2026-11-09
- #24453 `issue_24220_drop_collection_matching_26.0` → `release_26.0`, 2026-11-25
- #24483 `issue_24476_parsed_output_filters_26_1` → `release_26.1`, 2026-11-25
- #24491 `issue_24438_select_comma_split_25.1` → `release_25.1`, 2026-12-01
- #24524 `upgrade_advice_structured_like` → `dev`, 2026-12-16
- #24539 `issue_24485_collection_count_zero_26.0` → `release_26.0`, 2026-11-25
- #24549 `issue_22598_login_prompt_26.2` → `release_26.2`, 2026-12-02
- #24742 `issue_24722_unversioned_tool_preflight_26_2` → `release_26.2`, 2026-11-11
- #24771 `issue_24648_shed_field_border` → `dev`, 2026-11-23
- #24819 `bool_expr_instance_evaluator_25.1` → `release_25.1`, 2026-11-10
- #24855 `reference_data_followups` → `dev`, 2026-11-23
- #24902 `job_cache_own_metadata_files_25_1` → `release_25.1`, 2026-11-16
- #25049 `issue_25040_collection_paths_rewrite_26_2` → `release_26.2`, 2026-11-23
- #25051 `gform_input_swap_e2e_tests` → `dev`, 2026-11-23
- #25067 `issue_25004_mapped_job_outputs_26_1` → `release_26.1`, 2026-11-24
- #25077 `tool_help_relative_images` → `dev`, 2026-12-18
- #25235 `stock_tools_review_clean` → `release_25.1`, 2026-12-07
- #25502 `first_contribution_check` → `dev`, 2026-12-23
- #25512 `tool_patches_block_unreadable_25_1` → `release_25.1`, 2026-12-28
- #25539 `workbook_wide_sheets_26_2` → `release_26.2`, 2026-12-29
- #25540 `workbook_numeric_cells_26_2` → `release_26.2`, 2026-12-29
- #25547 `stacked_checkbox_target_size` → `dev`, 2026-12-28
- #25552 `backport_24113_icon_listeners_26_2` → `release_26.2`, 2026-12-28
- #25554 `fix_client_a11y_warnings` → `dev`, 2026-12-28
- #25574 `selenium_dataset_actions` → `dev`, 2026-12-29

## Closed unmerged

- #24552 `staging_workflow_parameter_lists`: `ready` → `branches_need_decision`; mvdbeek's alternative #25190 merged 2026-12-18.

## Moved

- `gtn_webhook_proxy_probe_26_2` #25549, `toolshed_install_tool_panel_26_2` #25550: `ci_wait` → `ready`; CI green, undrafted (Automatic Actions).
- `issue_20900_invocation_validation` #25546: `author_work` → `ready`; already out of draft, CI green.
- `extract_next_followups` #24225: `ci_wait` → `draft_ready`; green, stays draft [WIP] at John's request.
- `selenium_standalone_package` #25559: `ready` → `attention`; conflicts with `dev`, mvdbeek's review unanswered.
- `issue_24174_invocation_rerun_lineage` #24786: `ready` → `attention`; approved, mvdbeek's 2026-12-23 comment unanswered.
- `wf_tool_state` #22996, `vitest_readability` #24038, `vitest_story_play` #24300: `ci_wait` → `author_work`; conflicts.
- `tes_task_state_polling`, `wes_api_fixes_26_0`: `branches_implemented_needs_ci` → `branches_implemented`; fork CI green.
- `workflow_test_collection_types_26_2`: same; its one red is macOS startup, which never got a runner.

## Not acted on

- Reruns: none. #24480 has a related mypy red; other diagnosed reds are on conflicting PRs or stale fork runs.
- Fork CI reds without a diagnosis in the notes: `tool_patches`, `tool_security_static_findings`, `issue_24545_oom_kill_detection`, `issue_24375_restriction_string_roundtrip_26.1`, `issue_24376_library_download_test_26_2`, `citation_fetch_hardening_26.1`, `issue_24474_collection_input_type_26.2`, `issue_24264_library_metadata_file_name_25.1`.
- No fork CI run on the current head: `mapping_axes_model`, `cwl_fixes_5`.

## Untracked open PRs

None.

## Mismatches: active records with no queue entry

`custom_build_no_converter_400_26.0`, `issue_24199_workflow_numeric_bounds_26.0`, `job_parameters_input_access_25.1`, `mulled-hash`, `selenium_apply_rules_nest_menus`, `selenium_dataset_tags_auto_detect`, `selenium_tool_form_helpers`, `selenium_workflow_preview_import_26.2`, `stock_tools_known_findings`, `stock_tools_review_clean_26_0`, `stock_tools_review_clean_26_1`, `stock_tools_review_clean_26_2`, `tool_security_findings_docs`, `tool_security_review_spec`, `tool_security_tooling`, `tool_security_unsure_docs`, `vitest_stories`, `workflow_input_pipe_names_nested`, `workflow_input_pipe_names_top_level`, `workflow_input_pipe_names_validation`.

## Worktrees

- Removed: `issue_23978_parameter_tools_xsd`, `issue_24438_select_comma_split_25.1`, `issue_22598_login_prompt_26.2`, `first_contribution_check`, `workbook_numeric_cells_26_2`.
- Kept, clean but with local commits that aren't in the merged PR head (older pre-rebase versions, by the look of it): `issue_24173_invocation_selection_urls` (4), `upgrade_advice_structured_like` (1), `tool_help_relative_images` (10), `workbook_wide_sheets_26_2` (1).
- Kept, pending the abandon decision: `staging_workflow_parameter_lists`.
