---
upstream_base_branch: dev
---
# Workflow UI tests

- [Open PR](https://github.com/jmchilton/galaxy/compare/dev...jmchilton:galaxy:selenium_workflow_tests?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/selenium_workflow_tests)

## Status

Being implemented: six commits cherry-picked from `galaxy_ui_driver` onto `dev`, not yet reviewed or hardened.

No PR.

CI has not run.

## Scope

E2E tests for workflows extracted from [`galaxy_ui_driver`](../galaxy_ui_driver/index.md): publishing from the sharing page, opening an invocation's report from its Report tab, where the workflow card's Download button points, and hiding an output and setting a runtime parameter in the editor. Two helper commits come first: opening a workflow by a name with a colon, and picking a uniquely titled card without waiting for search.

Independent of [`selenium_upload_history_tests`](../selenium_upload_history_tests/index.md), which also touches `navigates_galaxy.py` and `navigation.yml`.

## Decisions

- 2026-12-30, John (relayed by `gx_standing`): accept scope expansions that keep the branch mostly new tests and test infrastructure, including a second one. No product behavior changes beyond selectors; list bugs in the debrief.
