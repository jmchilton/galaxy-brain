# Re-scope debrief

The first scope evaluation (`earlier_drafts/1/scope_evaluation.md`) recommended one more modest expansion: five E2E tests of untested behavior, one test of the form filler's label path and one small helper, with no client change. The coordinator had approved expansions of this kind in advance, so I applied it without parking. Its optional seventh item, copying the tool's link and id from the options menu, is left out.

## Applied

- **`tool_form_version` and `tool_form_wait_for_version`.** They read and wait on the version in the form's header. `test_rerun_with_non_latest_version` waits on it in place of scanning the versions menu, and `tool_form_select_version` waits for the reload.
- **`test_newer_version_badge_switches_to_latest`.** No badge on the latest version, a badge after switching to 0.1, and on a rerun of a 0.1 job the badge switches the form to the latest.
- **`test_rerun_restores_multiple_datasets`.** A rerun of a `multi_data_param` job selects both of its `f1` datasets in order and the new job reads them again.
- **`test_tool_form_fill_multiple_datasets_by_label`.** A list that names a dataset by option label.
- **`test_tool_form_fill_collection_for_multiple_data_parameter_runs_one_job`.** A list collection picked for a `multiple="true"` input is reduced into one job.
- **`test_run_disabled_until_required_dataset_available`.** With an empty history the input shows its error and Run is disabled; once a dataset exists the tool runs.
- **`test_favorite_tool_from_tool_panel_search`.** The star beside a search result favorites the tool and the form's star follows.

All seven new or changed tests pass under Playwright and under Selenium.

## A product bug found on the way

The "Newer version available" badge does nothing after a switch from the versions menu: the menu changes the form without changing the route, and the badge pushes the route that is already showing. The badge test clicks it on a rerun's form, where it works. Recorded as the incubating issue [`tool_form_newer_version_badge_noop`](../../../issues_incubator/incubating/tool_form_newer_version_badge_noop/index.md).

The evaluation also suggested issues for two earlier observations, recorded together as [`tool_panel_no_results_lists_all_tools`](../../../issues_incubator/incubating/tool_panel_no_results_lists_all_tools/index.md): a filter with no matches lists the whole toolbox, and every favorite star shares one id.

## Record

- The state before this expansion is the alt branch `selenium_tool_form_tests_alt_first_expansion` at `83ac2688773` (`alts/first_expansion.md`).
- The review of the expansion is in `subagents/rescope_review.md`: nothing blocking, five findings acted on.
- The first-round hardening debriefs moved to `earlier_drafts/1/`, and hardening runs again from the start.
