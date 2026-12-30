# Component - Workflow List and Sharing UI

Document the client workflow lists and how a workflow is found, acted on and published from them.

Cover:

- **Lists.** `client/src/components/Workflow/List/` (`WorkflowList.vue`, `WorkflowCardList.vue`, `WorkflowCard.vue`, tabs for my, shared with me, published and curated), and how cards derive their title, badges and actions (`useWorkflowCardActions.ts`), including the element ids E2E selectors use.
- **Search.** `workflowFilters.ts` per tab, the debounce and loading overlay, invalid filters blocking the search, and the server side: `index_query` in `lib/galaxy/managers/workflows.py` with `filter_terms` in `lib/galaxy/util/search.py` (short and excess raw words dropped), plus sorting and pagination. Say which names can't be searched as typed.
- **Sharing and download.** `Sharing/SharingPage.vue` for workflows (accessible, publish, share with users), the sharing API it calls, and the card's Download link.
- **E2E helpers.** The `workflow_index_*` and by-name helpers in `lib/galaxy/selenium/navigates_galaxy.py` and the `workflows` entries in `navigation.yml`, with what they assume about search and card order.

Leave out `Filtering` internals and `GridList` (requested separately as `client_grids_and_filtering.md`), workflow import ([[Component - Workflow Import]]), and the run form (`workflow_run_form.md`).

## Why

`selenium_workflow_tests` changes how E2E helpers search for and pick a workflow card, which depends on client filter parsing and server term dropping together, and tests publishing and download. No note covers the list or sharing UI; [[Component - Workflow API]] lists the `search` keys but not how terms are parsed or what the client sends.

## Requested by

- vault/repositories/galaxy/branches/active/selenium_workflow_tests/brain_research.md: needed the list's search and card lookup behaviour to judge the by-name helper changes, and the sharing page for the publish test.
