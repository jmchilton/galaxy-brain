# Alt: original scope

Branch `selenium_workflow_tests_alt_original_scope` on the `jmchilton` remote, at `b198d821172`.

This is the branch as it stood when the first scope evaluation ran: 15 commits on upstream `dev` at `bdcf3575aba`, eight helper, refactor and test-hook commits followed by seven one-test commits.

The working branch differs from it in three small ways, all from that scope evaluation (`earlier_drafts/1/scope_evaluation.md`):

- `workflow_delete_by_name` finds and clicks the card's Delete item inside the card retry, in a new commit after "Let a workflow card lookup do something other than click".
- The two `test_workflow_run.py` tests that open an invocation report wait on `invocations.report_component` in place of a bare `.markdown-component`, folded into the commit that marks the report.
- The unit test of `workflow_search_term` gained a case with two colons.

The evaluation's third recommendation, a `data-step-rebuilding` marker driven by a new counter in the editor's `Index.vue`, was left out of both branches. It adds client state, which is more than a selector, so it waits for a decision.

The working branch also has later review fixes this branch lacks, among them the collection Report tab test, the owner badge check and opt-out decorator on the publish test, the attachment header check in `test_download`, and the by-id checks in the Report tab test.
