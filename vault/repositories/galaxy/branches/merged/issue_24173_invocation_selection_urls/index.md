---
pr: 24307
upstream_base_branch: dev
---
# Invocation selection URLs — issue #24173

- [PR #24307](https://github.com/galaxyproject/galaxy/pull/24307)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/issue_24173_invocation_selection_urls)

## Status

[#24307](https://github.com/galaxyproject/galaxy/pull/24307) merged into `dev` 2026-12-07 as `9e31d024d1e`; the rest of this section predates the merge.

Rebased onto `dev` `5a26f9e96e7` and pushed at `2eef530fdd3`; John's final read-through (including the human-read checklist item) is still pending.

[#24307](https://github.com/galaxyproject/galaxy/pull/24307) is open and non-draft against `dev`; all five inline replies and the summary response to mvdbeek are posted.

CI on `2eef530fdd3` pending; `0e56e22f36a` failed `test_mapped_job_selection_urls` because dev's `34e428ffef6` dropped `workflow_editor.node.by_id` (now `node._(id=)`); selenium not rerun locally.

## Branch

- Issue: https://github.com/galaxyproject/galaxy/issues/24173
- Worktree: `/Users/jxc755/projects/worktrees/galaxy/branch/issue_24173_invocation_selection_urls`
- Stacked on [prep](../../active/issue_24173_invocation_selection_prep/index.md); its four commits are carried here rebased onto `dev` (prep's own branch still at `195bbc6c7e0` on `5bf7abf5e32`).

## Decisions

- John split independently useful fixes and baselines into prep; new APIs (GenericItem controlled expansion) stay with their consumers here.
- Graph centering and Steps-list scrolling are asserted in browser tests, not jsdom/VTU fakes.
- Accidental PR (2026-10-20): kept #24307 as draft; title is the first `pr_titles.md` option, body is `pr_description.md` (screenshots on fork branch `pr-assets-issue_24173_invocation_selection_urls`), labels from `pr_tags.md`. Not an approval; undraft only after John's read-through.
- Polish (2026-10-20): delete baseline-only `Analysis.test.ts`; strip unresolvable `job`/`output`/`step_tab` once the step or invocation is terminal; add a browser test for `output=` links.

- Rebase (2026-10-23): `1dd5eb07d8e` → `d0b76746d47` on `dev` `f1772b6775d`. Dev's `956c561c8a2` replaced `WorkflowInvocationSteps.test.ts` mocking (`useInvocationGraph` → `workflowStore.getFullWorkflowCached`), so the grouped-input selection test was ported onto dev's mocks (hoisted `steps`/`selection`), with `order_index: 0` added to dev's invocation fixture since step lookup is by order index. Selenium file: kept both new tests. Later polish edits to that test replayed by hand. Component code merged cleanly; 27 vitest files (159 tests) in Invocation/, WorkflowInvocationState/, invocationSelection, GenericItem, entry/analysis pass; selenium not run.

- Rebase (2026-11-09): `0e46a8984b4` → `0e56e22f36a` on `dev` `e4c2dec84b1`. Dev's `b1bdb4a3271` added `/tools/list` keep-mounted logic and its own `Analysis.test.ts`: `routerViewKey` now combines it with `reuseOnQueryChange`; our branch's Analysis test dropped (final state equals dev's file, since polish had reduced it to a case dev already covers). 29 vitest files (167 tests) pass; needed `pnpm install` for dev's happy-dom bump and `--no-experimental-webstorage`.

- Rebase (2026-11-12): `0e56e22f36a` → `2eef530fdd3` on `dev` `5a26f9e96e7`, clean; one commit swaps `node.by_id` for `node._(id=)`.

## Review response

- [mvdbeek posted replies](review_response_mvdbeek_1.md) · [Changes, validation and revision snapshot](review_response_mvdbeek_1_debrief.md)

## Polish

- [PR description](pr_description.md) · [Titles](pr_titles.md) · [Tags](pr_tags.md)
- [Polish debrief](polish_debrief.md) · [Checklist evaluation](subagents/polish_checklist.md)
- [Screenshots](screenshot_debrief.md) (PNGs in ignored `screenshots/`)

## History

- [Plan](plan.md) · [Initial implementation](initial_implementation_debrief.md) · [Implementation handoff](implementation_debrief.md) · [Prep extraction](extraction_debrief.md)
- [Phase 1 review](subagents/phase1_review.md) · [Phase 2 review](subagents/phase2_review.md) · [Label-resolution review](subagents/label_resolution_review.md) · [Final browser-test review](subagents/final_e2e_review.md)
- [Test challenge](test_challenges_debrief.md) · [Strict quality review](thermo_nuclear_review.md) · [Scope evaluation](scope_evaluation.md) · [E2E polish](polish_e2e_tests_debrief.md)
- [Validation environment](validation_environment.md)
