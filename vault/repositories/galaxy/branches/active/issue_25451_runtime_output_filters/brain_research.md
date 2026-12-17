```yaml
documents:
  - path: vault/repositories/galaxy/reviews/active/25260/learning_galaxy.md
    why: Walkthrough of the code this branch builds on - the two filter runs in a map-over, how dropped elements get skipped placeholders, and why the first decision still wins.
    load_when: Before touching plan_implicit_outputs, precreation, or placeholder filling.
  - path: vault/repositories/galaxy/issues/wip/25451/debrief.md
    why: Evidence and caveats behind the proposal - what was reproduced (editor table, bools order, tool-run table), what was only read (ImageMagick, vg giraffe, dada2_paired), and the #25201 trade-off.
  - path: vault/repositories/galaxy/issues/wip/25451/raw.md
    why: Raw runtime evidence from #25260 and the original reproduction workflow and tools.
    load_when: Writing the API, workflow framework and editor tests.
  - path: vault/repositories/galaxy/reviews/active/25260/risks.md
    why: States the semantic commitment (filtered element means null expression.json, like a when-skipped step) and the Job.io_dicts change; the branch extends both.
  - path: vault/repositories/galaxy/reviews/active/25260/test_challenges_debrief.md
    why: Test plan for the existing per-element filter tests (workflow .gxwf.yml, job cache, integration); the new tests should reuse their patterns and tools (output_filter_by_element.xml).
    load_when: Writing tests.
  - path: vault/repositories/galaxy/reviews/archived/24155/index.md
    why: Scheduler side of filtered outputs - optional inputs consuming a filtered-out output; changes when outputs newly exist and hold nulls.
    load_when: Judging the "optional inputs of later steps change" consequence.
  - path: vault/repositories/galaxy/issues_incubator/incubating/editor_lists_of_optional_datasets/proposal.md
    why: Companion issue; the editor type for mapped outputs whose filters depend on runtime values (list with null elements) is deferred there.
    load_when: Deciding editor output typing and scope boundaries.
  - path: vault/repositories/galaxy/branches/active/issue_24476_parsed_output_filters_26_1/implementation_debrief.md
    why: Exposes parsed output filters as strings for tool-util consumers; a shared check could reuse it, and any change to filter semantics should keep it consistent.
    load_when: If the check is placed in or shared with tool_util.
  - path: vault/research/Component - Collection Tool Execution Semantics.md
    why: Mapping semantics, linked vs cross-product, element identifier flow; background for what "mapped over a runtime value" means.
  - path: vault/research/Component - Workflow Editor Terminals.md
    why: Map-over propagation in the editor and how get_all_outputs results become terminals; relevant to newly offered outputs.
    load_when: Reviewing the editor-side change.
research_requests:
  - vault/agents/gx_research/todo/tool_output_filters_and_conditional_outputs.md
  - vault/agents/gx_research/todo/tool_output_collection_types_and_mapped_structure.md
```
