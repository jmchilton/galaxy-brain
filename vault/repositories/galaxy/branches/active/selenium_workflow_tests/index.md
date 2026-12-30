---
upstream_base_branch: dev
---
# Workflow UI tests

- [Open PR](https://github.com/jmchilton/galaxy/compare/dev...jmchilton:galaxy:selenium_workflow_tests?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/selenium_workflow_tests)

## Status

Implemented and hardened, READY for review: 17 commits on `dev` at `bdcf3575aba`, head `c79372cdc0c` on the `jmchilton` remote. See [`implementation_debrief.md`](implementation_debrief.md).

No PR.

CI has not run. Local runs are Playwright only; nothing has run under Selenium.

One decision is open for John: a `data-step-rebuilding` marker in the editor, which needs new client state and is not on the branch.

## Scope

E2E tests for workflows extracted from [`galaxy_ui_driver`](../galaxy_ui_driver/index.md), with the helpers they need:

- opening a workflow by a name with a colon or of short words;
- publishing from the sharing page;
- an invocation's Report tab, with datasets and with collections;
- where the workflow card's Download button points;
- hiding an output and setting a parameter at runtime in the editor.

Hardening added a shared workflow card lookup and a wait for the editor's save in place of fixed sleeps. Scope was expanded twice (`implementation_rescope_debrief.md`); the earlier states are the alt branches in `alts/`.

Independent of [`selenium_upload_history_tests`](../selenium_upload_history_tests/index.md), which also touches `navigates_galaxy.py` and `navigation.yml`; the two merge cleanly.

## Decisions

- 2026-12-30, John (relayed by `gx_standing`): accept scope expansions that keep the branch mostly new tests and test infrastructure, including a second one. No product behavior changes beyond selectors; list bugs in the debrief.
