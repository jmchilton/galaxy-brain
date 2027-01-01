```yaml
documents:
  - path: vault/repositories/galaxy/issues_incubator/incubating/invocation_page_paused_jobs_as_running/debrief.md
    why: Browser-checked behavior the fix must keep (Cancel deletes paused jobs; polling is how the open page sees a rerun), the choices left to the implementer, and why to build on the parent branch.
  - path: vault/research/Component - Invocation Graph View.md
    why: Maps the polling loops and what hangs on "terminal"; written against dev. On release_26.0, InvocationGraph also stops its own loop on that flag (is-terminal from the Overview) and starts it only on mount, so check the graph still follows a rerun.
    load_when: Deciding what "settled" changes for polling, and checking the Overview graph.
  - path: vault/repositories/galaxy/branches/active/invocation_failed_jobs_text_26_0/implementation_debrief.md
    why: The parent branch's progress text and Debug tab changes, its tests, and its conflicts merging forward, which this branch inherits.
  - path: vault/repositories/galaxy/branches/merged/issue_24138_invocation_graph_refresh/implementation_debrief.md
    why: On release_26.2 and later the graph and Steps tab follow the parent's poll instead of their own loop and the isTerminal prop, so slowing or stopping the poll affects them too.
    load_when: Choosing the polling behavior and checking the merge forward.
  - path: vault/research/Component - E2E Tests - Writing.md
    why: Selenium and Playwright test conventions for asserting on the Debug tab and Cancel button of a run with paused jobs.
    load_when: Extending test_workflow_invocation_details.py.
research_requests:
  - vault/agents/gx_research/todo/workflow_invocation_cancellation_and_terminal_states.md
```
