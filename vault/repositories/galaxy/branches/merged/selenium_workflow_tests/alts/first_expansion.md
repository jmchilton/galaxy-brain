# Alt: first expansion

Branch `selenium_workflow_tests_alt_first_expansion` on the `jmchilton` remote, at `0b36d52f190`.

This is the branch after the first scope expansion and the second hardening round: 16 commits on upstream `dev` at `bdcf3575aba`, nine helper, refactor and test-hook commits followed by seven one-test commits.

The working branch differs from it in two ways, both from the second scope evaluation (`earlier_drafts/2/scope_evaluation.md`) and both confined to the invocation report:

- The six flat `invocations.report*` selectors became one `invocations.report` sub-component, reached as `invocations.report._` in the tests.
- A new test, `test_report_tab_with_collections`, in its own commit after the Report tab test, with two selectors for a collection in the report's input and output tables. The two Report tab tests share a private helper that opens the tab.

The working branch also has later review fixes this branch lacks: `requires_new_published_objects` on the publish test, the scroll that makes report rows load their item, and the failed-save check in `workflow_editor_click_save`.
