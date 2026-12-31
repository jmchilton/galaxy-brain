---
upstream_base_branch: dev
pr: 25627
pr_title: "Add workflow browser tests (publish, Report tab, card Download, editor edits) and wait for the editor's save"
---
# Workflow UI tests

- [PR #25627](https://github.com/galaxyproject/galaxy/pull/25627)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/selenium_workflow_tests)

## Status

Merged to `dev` 2026-12-31 as `ef99dce0a2a`, head `ac9c1ee3515`.

[#25627](https://github.com/galaxyproject/galaxy/pull/25627) is merged.

One follow-up is open for John: a `data-step-rebuilding` marker in the editor, which needs new client state ([`implementation_debrief.md`](implementation_debrief.md)).

## Scope

E2E tests for workflows extracted from [`galaxy_ui_driver`](../../active/galaxy_ui_driver/index.md), with the helpers they need:

- opening a workflow by a name with a colon or of short words;
- publishing from the sharing page;
- an invocation's Report tab, with datasets and with collections;
- where the workflow card's Download button points;
- hiding an output and setting a parameter at runtime in the editor.

Hardening added a shared workflow card lookup and a wait for the editor's save in place of fixed sleeps. Scope was expanded twice (`implementation_rescope_debrief.md`); the earlier states are the alt branches in `alts/`.

Independent of [`selenium_upload_history_tests`](../selenium_upload_history_tests/index.md), which also touches `navigates_galaxy.py` and `navigation.yml`; the two merge cleanly.

## Decisions

- 2026-12-30, John (relayed by `gx_standing`): accept scope expansions that keep the branch mostly new tests and test infrastructure, including a second one. No product behavior changes beyond selectors; list bugs in the debrief.
