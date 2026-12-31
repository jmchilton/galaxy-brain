You will be given a BRANCH_DIRECTORY and WORKING_DIRECTORY for an implemented branch. Run these steps yourself, in order, giving each process to a subagent along with both directories (subagents can't launch their own) and `BRANCH_DIRECTORY/brain_research.md`, if present, as optional reading. Stop and report back if a step leaves the branch BLOCKED or ABANDON, or if the scope evaluation recommends a scope change.

When rerunning a step whose debrief already exists, first move the old debrief into `BRANCH_DIRECTORY/earlier_drafts/N/` for the next unused N.

Set each subagent's model and effort explicitly (default: your own), and have it start its debrief with `Run via <model> at <effort> effort.` For `/codex-review`, use the model and effort Codex reports, and leave the line out if it reports none.

Each step reruns only the tests it changed, per `_shared/GX_RUNNING_GALAXY.md`. Do the Selenium pass once, after the last step that changes E2E tests.

- If the branch added any new test code, have a subagent run `_shared/GX_PROCESS_CHALLENGE_TESTS.md` and implement the changes directly. It should write a debrief to `BRANCH_DIRECTORY/test_challenges_debrief.md`. If test changes are needed but cannot be implemented or ran correctly - status is BLOCKED.
- If the branch added any E2E/Selenium/Playwright tests (either before or after the test challenges above), have a subagent run `_shared/GX_PROCESS_POLISH_E2E_TESTS.md` and implement the changes directly. It should write a debrief to `BRANCH_DIRECTORY/polish_e2e_tests_debrief.md`.
- If the branch changes SQL or ORM queries, models, managers, list or API endpoints, or client polling/fetching, have a subagent run `_shared/GX_PROCESS_CHALLENGE_PERFORMANCE.md` and implement the changes directly. It should write a debrief to `BRANCH_DIRECTORY/performance_challenges_debrief.md`.
- If you're a Claude/Opus/Fable agent - run `/codex-review` on this branch and fix up recommendations Codex believes you should make unless you feel they don't make sense. Write a review debrief to `BRANCH_DIRECTORY/codex_review.md`.
- If this branch has more than 50 lines of implementation or test code or is touching intricate or substantial pieces of plumbing - have a subagent run `_shared/prompts/thermo-nuclear-code-quality-review.md` and address the review comments. Have the agent write a debrief of the process to `BRANCH_DIRECTORY/thermo_nuclear_review.md`.
- Have a subagent run `_shared/GX_PROCESS_REFACTOR_BASELINE.md` - this should result in `BRANCH_DIRECTORY/baseline_refactor.md`.
- Have a subagent run `_shared/GX_PROCESS_SCOPE_EVALUATION.md` - this should result in `BRANCH_DIRECTORY/scope_evaluation.md`. Read its first paragraph; if it recommends expanding or contracting scope, stop and report that.
- Run `_shared/GX_PROCESS_CHECK_BRANCH.md` and fix any errors.
- If this work touches the UI/client of Galaxy, have a subagent run `_shared/GX_PROCESS_SCREENSHOTS.md`. If screenshots are expected but cannot be generated - status is BLOCKED.

