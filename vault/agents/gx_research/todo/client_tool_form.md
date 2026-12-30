# Component - Client Tool Form

Document the client's tool run form, from the loaded build model to a submitted job.

Cover:

- **Shell and data flow.** `client/src/components/Tool/ToolForm.vue` and `ToolCard.vue`: loading and rebuilding via `/api/tools/{id}/build`, version switching, rerun (`build_for_rerun`), and the extra options (history, email, preferred object store, job cache, job remap, output tags).
- **Header buttons.** `ToolFavoriteButton` (through `ToolsList/useToolsListCardActions.ts` and `userStore` favorites), `ToolVersionsButton`, `ToolOptionsButton` (copy link and id, download, tool source, Tool Shed link, tour generator, webhooks), with each one's visibility conditions.
- **Data inputs.** `Form/Elements/FormData/`: mode buttons and `variants.ts` (single, multiple, collection; batch linked or product), what each mode submits, batch and map-over hints, defaults, and server paging.
- **Submission.** `Tool/submit/` (`submitAsync` against `/api/jobs`, `submitLegacy` against `/api/tools`, and when each is chosen), then the success panel.
- **Tests.** The vitest suites, `test_tool_form.py`, `test_tool_form_harness.py`, and the `tool_form` entries in `navigation.yml`.

Mark unmerged work that changes these as proposed. Leave out the workflow run form (`workflow_run_form.md`), the server's parameter parsing and state models (`Component - Tool State Dynamic Models`), the filler helpers' internals and the tool panel.

## Why

Adding tool form E2E tests needed the header buttons, data input modes and submission paths, and no note covers the client tool form. [[PR 21842 - Tool Execution Migrated to api jobs]] still describes submission through `services.js` with no legacy fallback, which `Tool/submit/index.ts` no longer matches. Several branches have changed these components.

## Requested by

- vault/repositories/galaxy/branches/active/selenium_tool_form_tests/: needed the data input modes, header buttons and submission path behind favorite and multiple-dataset run tests and their neighbors.
