---
upstream_base_branch: dev
record: galaxy/branches/galaxy_ui_driver
---
# gxui and the Galaxy UI changes behind it

- No PR yet · [branch record](../../../../repositories/galaxy/branches/active/galaxy_ui_driver/index.md) · [project](../../../../projects/playwright/index.md)

Land gxui, a CLI that drives a live Galaxy through Galaxy's own UI test abstractions, by first landing the UI fixes, helpers and E2E tests it needed. gxui is the tip commit; everything below it comes out as its own PR.

## Children

- [`toolshed_install_tool_panel_26_2`](../../../../repositories/galaxy/branches/active/toolshed_install_tool_panel_26_2/index.md) — [#25550](https://github.com/galaxyproject/galaxy/pull/25550) · `open` · `extracted` — Tool panel shows newly installed Tool Shed tools without a reload; targets `release_26.2`. Polished; `test_admin_toolshed` passes on 26.2 under Playwright and Selenium, which clears the Tool Shed hold.
- [`gtn_webhook_proxy_probe_26_2`](../../../../repositories/galaxy/branches/active/gtn_webhook_proxy_probe_26_2/index.md) — [#25549](https://github.com/galaxyproject/galaxy/pull/25549) · `open` · `extracted` — Tutorial mode opens the real GTN when Galaxy doesn't proxy it; targets `release_26.2`. Polished with root-URL tests, a fallback and a doc update.
- `selenium_interactive_tool_tests` — `wip` · `extracted` — Interactive tool tests, being extracted since 2026-12-31. Running status and stop; a second tool shows without a reload.
- [`selenium_tool_form_tests`](../../../../repositories/galaxy/branches/active/selenium_tool_form_tests/index.md) — `wip` · `extracted` — Eleven tool form tests (favorites, several datasets, reruns, newer version badge, Run disabled) and their helpers; two from here, nine from two scope expansions. Hardened 2026-12-31, head `d34e416bf23`; being polished.
- Activity Bar, masthead and flatten tests — `proposed` · `extracted` — Hide and show an activity, logged-out masthead, flatten `list:list:paired`, plus two renames.
- [`selenium_stories_core`](../../../../repositories/galaxy/branches/active/selenium_stories_core/index.md) — [#24137](https://github.com/galaxyproject/galaxy/pull/24137) · `open` · `related` — Test stories from Selenium and Playwright screenshots.

### Merged

- [`selenium_paired_list_swapped_26_2`](../../../../repositories/galaxy/branches/merged/selenium_paired_list_swapped_26_2/index.md) — [#25634](https://github.com/galaxyproject/galaxy/pull/25634) · `merged` · `related` — `test_build_paired_list_swapped` passes under Selenium; targets `release_26.2`. The clipped pair names behind it are [#25633](https://github.com/galaxyproject/galaxy/issues/25633).
- [`selenium_upload_history_tests`](../../../../repositories/galaxy/branches/merged/selenium_upload_history_tests/index.md) — [#25628](https://github.com/galaxyproject/galaxy/pull/25628) · `merged` · `extracted` — Twelve Upload panel and history archiving tests, plus helper refactors.
- [`selenium_workflow_tests`](../../../../repositories/galaxy/branches/merged/selenium_workflow_tests/index.md) — [#25627](https://github.com/galaxyproject/galaxy/pull/25627) · `merged` · `extracted` — Eight workflow tests, a shared card lookup and a wait for the editor's save.
- [`galaxy_test_base_clean_install_26_0`](../../../../repositories/galaxy/branches/merged/galaxy_test_base_clean_install_26_0/index.md) — [#25615](https://github.com/galaxyproject/galaxy/pull/25615) · `merged` · `related` — Declares every package `galaxy-test-base` and `galaxy-test-selenium` import; targets `release_26.0`.
- [`selenium_standalone_package`](../../../../repositories/galaxy/branches/merged/selenium_standalone_package/index.md) — [#25559](https://github.com/galaxyproject/galaxy/pull/25559) · `merged` · `stacked` — Makes `galaxy.selenium` usable outside the test suite.
- [`selenium_dataset_actions`](../../../../repositories/galaxy/branches/merged/selenium_dataset_actions/index.md) — [#25574](https://github.com/galaxyproject/galaxy/pull/25574) · `merged` · `extracted` — Datatype change and convert, Copy Link, error report, tool logs, Show Related Items, Datasets list and its bulk actions.
- [`selenium_workflow_preview_import_26.2`](../../../../repositories/galaxy/branches/merged/selenium_workflow_preview_import_26.2/index.md) — [#25551](https://github.com/galaxyproject/galaxy/pull/25551) · `merged` · `extracted` — Public workflow preview and import; TRS launch links that open the run form.
- [`galaxy_test_base_celery_import_26_0`](../../../../repositories/galaxy/branches/merged/galaxy_test_base_celery_import_26_0/index.md) — [#25541](https://github.com/galaxyproject/galaxy/pull/25541) · `merged` · `related` — `galaxy_test.base.api` imports without `galaxy-app`; targets `release_26.0`.
- [`tool_open_tool_shed_ids`](../../../../repositories/galaxy/branches/merged/tool_open_tool_shed_ids/index.md) — [#24142](https://github.com/galaxyproject/galaxy/pull/24142) · `merged` · `extracted` — Tool panel search by a Tool Shed id.
- [`playwright_timeout_retry_once`](../../../../repositories/galaxy/branches/merged/playwright_timeout_retry_once/index.md) — [#24139](https://github.com/galaxyproject/galaxy/pull/24139) · `merged` · `extracted` — Retry a Playwright timeout once.
- [`workflow_open_exact_title`](../../../../repositories/galaxy/branches/merged/workflow_open_exact_title/index.md) — [#24317](https://github.com/galaxyproject/galaxy/pull/24317) · `merged` · `extracted` — Open a workflow whose title prefixes another.
- [`workflow_editor_second_subworkflow`](../../../../repositories/galaxy/branches/merged/workflow_editor_second_subworkflow/index.md) — [#24314](https://github.com/galaxyproject/galaxy/pull/24314) · `merged` · `extracted` — Insert two subworkflows from the editor.
- [`workflow_editor_run_cancel`](../../../../repositories/galaxy/branches/merged/workflow_editor_run_cancel/index.md) — [#24318](https://github.com/galaxyproject/galaxy/pull/24318) · `merged` · `extracted` — Run from the editor, pick a dataset, cancel.
- [`selenium_multiview_copy`](../../../../repositories/galaxy/branches/merged/selenium_multiview_copy/index.md) — [#24334](https://github.com/galaxyproject/galaxy/pull/24334) · `merged` · `extracted` — Copy between histories in Multiview.
- [`selenium_history_datatype_citations`](../../../../repositories/galaxy/branches/merged/selenium_history_datatype_citations/index.md) — [#24329](https://github.com/galaxyproject/galaxy/pull/24329) · `merged` · `extracted` — Bulk datatype change; tool references export.
- [`selenium_collection_build_convert`](../../../../repositories/galaxy/branches/merged/selenium_collection_build_convert/index.md) — [#24341](https://github.com/galaxyproject/galaxy/pull/24341) · `merged` · `extracted` — Build, rename and convert collections.
- [`custom_build_from_fasta`](../../../../repositories/galaxy/branches/merged/custom_build_from_fasta/index.md) — [#24312](https://github.com/galaxyproject/galaxy/pull/24312) · `merged` · `extracted` — Custom build from a history FASTA.
- [`user_activation_register_masthead`](../../../../repositories/galaxy/branches/merged/user_activation_register_masthead/index.md) — [#24301](https://github.com/galaxyproject/galaxy/pull/24301) · `merged` · `extracted` — Register from the masthead through email activation.
- [`selenium_dataset_tags_auto_detect`](../../../../repositories/galaxy/branches/merged/selenium_dataset_tags_auto_detect/index.md) — [#24347](https://github.com/galaxyproject/galaxy/pull/24347) · `merged` · `extracted` — Add Tags; Attributes tab Auto-detect.
- [`selenium_apply_rules_nest_menus`](../../../../repositories/galaxy/branches/merged/selenium_apply_rules_nest_menus/index.md) — [#24773](https://github.com/galaxyproject/galaxy/pull/24773) · `merged` · `extracted` — Apply rules from the rule builder menus.
- [`selenium_tool_form_helpers`](../../../../repositories/galaxy/branches/merged/selenium_tool_form_helpers/index.md) — [#24331](https://github.com/galaxyproject/galaxy/pull/24331) · `merged` · `extracted` — Tool form fill and describe helpers.
- [`selenium_delete_items_dataset_privacy`](../../../../repositories/galaxy/branches/merged/selenium_delete_items_dataset_privacy/index.md) — [#24380](https://github.com/galaxyproject/galaxy/pull/24380) · `merged` · `extracted` — Delete, undelete and purge; private datasets.
- [`library_collection_selected_history_26.1`](../../../../repositories/galaxy/branches/merged/library_collection_selected_history_26.1/index.md) — [#24399](https://github.com/galaxyproject/galaxy/pull/24399) · `merged` · `extracted` — Library collection import goes to the picked history.
- [`selenium_upload_data_library`](../../../../repositories/galaxy/branches/merged/selenium_upload_data_library/index.md) — [#24452](https://github.com/galaxyproject/galaxy/pull/24452) · `merged` · `extracted` — Add library datasets to a history.
- [`selenium_history_filters_ftp_notice`](../../../../repositories/galaxy/branches/merged/selenium_history_filters_ftp_notice/index.md) — [#24458](https://github.com/galaxyproject/galaxy/pull/24458) · `merged` · `extracted` — History filters; FTP server notice restored.
- [`selenium_resume_paused_purge_deleted`](../../../../repositories/galaxy/branches/merged/selenium_resume_paused_purge_deleted/index.md) — [#24520](https://github.com/galaxyproject/galaxy/pull/24520) · `merged` · `extracted` — Resume paused jobs; purge from the Storage Dashboard.
- [`selenium_data_formats_interval_columns`](../../../../repositories/galaxy/branches/merged/selenium_data_formats_interval_columns/index.md) — [#24439](https://github.com/galaxyproject/galaxy/pull/24439) · `merged` · `extracted` — Accepted formats; interval columns.
- [`selenium_history_import_purge`](../../../../repositories/galaxy/branches/merged/selenium_history_import_purge/index.md) — [#24440](https://github.com/galaxyproject/galaxy/pull/24440) · `merged` · `extracted` — Import a shared history; purge all histories.
- [`selenium_history_panel_switch`](../../../../repositories/galaxy/branches/merged/selenium_history_panel_switch/index.md) — [#24444](https://github.com/galaxyproject/galaxy/pull/24444) · `merged` · `extracted` — Switch histories from the panel.
- [`selenium_tool_form_use_cached_job`](../../../../repositories/galaxy/branches/merged/selenium_tool_form_use_cached_job/index.md) — [#24451](https://github.com/galaxyproject/galaxy/pull/24451) · `merged` · `extracted` — Job cache switch on the tool form.
- [`selenium_faq_account_workflow_display_26.2`](../../../../repositories/galaxy/branches/merged/selenium_faq_account_workflow_display_26.2/index.md) — [#24482](https://github.com/galaxyproject/galaxy/pull/24482) · `merged` · `extracted` — Account and workflow display FAQs.
- [`workflow_editor_connection_helpers`](../../../../repositories/galaxy/branches/merged/workflow_editor_connection_helpers/index.md) — [#24370](https://github.com/galaxyproject/galaxy/pull/24370) · `merged` · `extracted` — Workflow editor connection helpers.

## Decisions

- 2026-12-27, John: harden and polish these one after another, because the host is short on memory: `gtn_webhook_proxy_probe_26_2`, `toolshed_install_tool_panel_26_2`, `selenium_standalone_package`. Hold the tool panel PR until the main Tool Shed is back and `test_admin_toolshed` passes on 26.2. Then extract the test groups, dataset tests first.
- 2026-12-27, John: `selenium_standalone_package` takes both expansions (collection upload hids, standalone-use README section). `toolshed_install_tool_panel_26_2` also refreshes when an install or uninstall request finishes; keep it a client-side change.
- 2026-10-06, John: never PR this branch as is, and don't polish it.
- 2026-10-09, John: break it into PRs that each add E2E coverage. The breakdown is in [the upstreaming plan](../../../../projects/playwright/GALAXY_UI_DRIVER_UPSTREAM.md).
- 2026-12-26, John: track it here as a standing branch and restack onto `dev`. Remaining tests target `dev`; only the two client fixes target `release_26.2`.
- 2026-12-29, John: merge #25559 once its CI is greenish. Clean up worktrees of merged branches.
- 2026-12-29, John: rebase #24137 and drop its celery commit. Extract the upload and history tests and one more group with `gx_workhorse`, accepting reasonable scope expansions while a branch stays mostly new, valuable tests and test infrastructure; polish each that hardens without needing John. The second group is the workflow tests, started after the first hardens because the host is short on memory.
- 2026-12-30, John: fix `test_build_paired_list_swapped` first. Once it's hardened and polished, do the remaining groups one at a time: tool form, interactive tools, then Activity Bar, masthead and flatten. Allow extra room for scope expansion; if a branch still gets stuck, pin it for John and start the next.
- Commits only gxui motivates (CDP port, saved storage state) go up with gxui.
