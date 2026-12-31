# Re-scope debrief

The first scope evaluation (`earlier_drafts/1/scope_evaluation.md`) recommended a modest expansion of three pieces of test infrastructure. I applied two of them and one small optional item, and left the third for a decision. The coordinator had approved expansions of this kind in advance, so the branch was not parked.

## Applied

- **Delete inside the card retry.** `workflow_delete_by_name` now opens the card's menu and clicks Delete through `_with_workflow_card`, in a new commit after "Let a workflow card lookup do something other than click".
- **Report tests on the marked report.** `test_execution_with_custom_invocation_report` and `test_execution_with_images_in_report` wait on `invocations.report_component`, folded into the commit that marks the report.
- **One more unit assertion.** `workflow_search_term("a: bb: c") == "bb"` pins the longest-part rule, folded into the colon commit.

The four E2E tests these touch pass under Playwright, and the unit test passes.

## Left out, for a decision

- **A `data-step-rebuilding` marker.** It would let `save_after_node_form_changes` and four pre-save sleeps go. It needs a counter in the editor's `Index.vue`, which is new client state and so more than the selectors and inert attributes this branch is allowed. The evaluation gives the full recipe and a rule for dropping it if it proves flaky.

## Record

- The earlier state is the alt branch `selenium_workflow_tests_alt_original_scope` at `b198d821172`, described in `alts/original_scope.md`.
- The review of the expansion is in `subagents/rescope_review.md`: nothing blocking, one commit message corrected.
- The first-round hardening debriefs moved to `earlier_drafts/1/`, and hardening was run again from the start.

## Second re-scope

The second scope evaluation (`earlier_drafts/2/scope_evaluation.md`) recommended one more modest expansion, confined to the invocation report. The coordinator had approved a second expansion in advance, so I applied it in full.

- **Report selectors nested.** The six flat `invocations.report*` targets became an `invocations.report` sub-component. The first three and the two run tests' lines sit in the commit that marks the report; the rest sit in the Report tab test's commit.
- **`test_report_tab_with_collections`.** It runs a workflow that maps a tool over a list and waits for this run's input list and output list in the report's tables. It is its own commit after the Report tab test. The collection's element id in the page is `dataset_collection-<id>`, confirmed in the browser.

The two Report tab tests and the two run tests that open a report pass under Playwright; the Report tab tests passed three times. The state before this expansion is the alt branch `selenium_workflow_tests_alt_first_expansion` at `0b36d52f190` (`alts/first_expansion.md`). The second-round hardening debriefs moved to `earlier_drafts/2/`, and hardening was run a third time.

The evaluation agreed that the `data-step-rebuilding` marker should be a follow-up child branch once decided, and advised against converting the other `save_after_node_form_changes` call sites to the save-then-edit pattern, which holds only when one rebuild is the first change after a save.
