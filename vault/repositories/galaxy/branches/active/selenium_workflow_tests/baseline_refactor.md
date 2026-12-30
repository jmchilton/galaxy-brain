Run via Claude Fable 5.2 at default effort.

No refactoring of the base branch was performed in this round: the branch already opens with nine helper, refactor and test-hook commits that apply to the base on their own, and nothing in the eight test commits is a refactor of existing code that could move ahead of them.

## What was checked

The branch is 17 commits on upstream dev `bdcf3575aba`. I read each commit's diff and checked, at every commit, that each name the branch adds, moves or removes is defined wherever it is used (helpers in `navigates_galaxy.py` and the test files, the module-level fixtures, and the selectors in `navigation.yml`). No commit uses a name that a later commit defines.

The nine leading commits, in order:

1. `6b3789f0f66` picks an exactly titled workflow card without waiting for the search to filter.
2. `6ea34f9b83b` searches a colon-free part of a workflow's name, with a unit test for `workflow_search_term`.
3. `60dd01b27fb` adds `_with_workflow_card` so a card lookup can do something other than click.
4. `550dac22201` finds and clicks a card's Delete item inside the card retry.
5. `b32b041efa6` waits for the Published tab to be active.
6. `58bac22ee2f` drops the unused `workflow_sharing_click_publish`.
7. `0154a6f3a91` marks the invocation report with a `data-description`, adds the `invocations.report` component and moves the two existing report tests in `test_workflow_run.py` onto it.
8. `9a888f45219` replaces the sleep after the editor's Save with a wait on a `data-loading` marker and moves `assert_workflow_has_changes_and_save` into `navigates_galaxy.py`.
9. `c48d66645ae` reads saved steps by label through `_saved_steps_by_label` in the existing editor tests.

Each of these changes existing behaviour of helpers or existing tests and has existing callers, so each stands as a refactor of the base.

The eight test commits each add one test, with the helpers and selectors only that test needs:

- `7df92f0635b` (Report tab) carries `_run_and_open_report_tab`, `_wait_for_report_item` and the `invocations.report.row` selectors. The next commit, `0c1908911e1` (Report tab with collections), reuses all three and adds only its test and `REPORT_LIST_TEST_DATA`. These are new test helpers with no existing caller in the base, so they stay with the first test that uses them rather than moving ahead as a refactor.
- `fe593c3a0bf` (hide output) carries `workflow_editor_set_output_hidden`, its two selectors and `WORKFLOW_CAT_AND_CONSTRUCTS`; `66577393524` (runtime parameter) reuses the workflow fixture and adds `workflow_editor_set_runtime_value` and `parameter_field`.
- `d8242a6ff63` (download) carries `workflow_card_download_href`, which only `test_download` uses.
- `2df6492d79d` (publish) carries `published_owner_badge`, which only `test_publish_workflow` uses.

## Considered and left

- Moving `_run_and_open_report_tab`, `_wait_for_report_item` and the `row` selectors into their own commit ahead of the tests. They would then be a commit of unused code, since nothing in the base opens the Report tab; the branch's rule is that a helper first used by a test arrives with that test.
- Moving `WORKFLOW_CAT_AND_CONSTRUCTS` ahead of the two tests that share it. It is a fixture with no base consumer, for the same reason.

The quality review in this round rewrote the two Report tab commits (see `thermo_nuclear_review.md`) but did not change the order or number of commits.
