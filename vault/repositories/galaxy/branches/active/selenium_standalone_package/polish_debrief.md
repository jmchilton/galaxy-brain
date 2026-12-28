Run via claude-fable-5-2 at default effort.

# Polish debrief: selenium_standalone_package

Polished and ready for John's final review. Head `6cb54696d8d` on `jmchilton`, 16 commits on `dev` `7a37cb6d63d`, 63 files, +542/−268. No PR was opened and nothing was posted to GitHub.

```
created .../differential-review/snapshots/20261228T001320Z-polishing-6cb54696d8d1.json
  polishing @ 6cb54696d8d1 vs origin/dev (merge-base 7a37cb6d63d3)
  since 20261227T173801Z-revision-500976102fa0:
    commits: 4 same, 7 rebased, 5 changed, 0 new, 0 dropped
    hunks:   140 carried, 4 changed, 2 new, 0 dropped
    changed d4e367db8128 Rename workflow extraction outputs through rename_modal_rename (1 differing hunk)
    changed 8954abcaafd2 Wait for workflow extraction card toggles instead of sleeping (1 differing hunk)
    changed c84493d819d5 Count a composite upload as one dataset when predicting uploaded hids (3 differing hunks)
    changed 54f431003ec9 Resolve navigation paths to Targets, not just locators (1 differing hunk)
    changed f684049a8b65 Give every Galaxy UI context the Upload Activity helpers (0 differing hunks)
```

## Questions for John

The strengthening review raised three things that are design choices, so they were not acted on:

- **Keep a re-export at `galaxy_test.selenium.upload_activity_helpers`?** It would spare open PRs the import fix. It would not help classes that list the mixin before `SeleniumTestCase`, which now fail with an MRO `TypeError`.
- **Should `cli.py`'s `DriverWrapper` get the upload helpers?** It is still a bare `NavigatesGalaxy`, so the README's "Building CLI Tools" recipe and `dump_tour` can't call `upload_context`. #24137 edits `cli.py`, which argues for leaving it.
- **Should the description say `galaxy.selenium` is not a stable API?** The reviewer proposed a highlighted sentence saying the helpers keep changing with the UI. It is not in the description; the Risks section only says outside callers may come to depend on the new names.

## CI

Fork CI on the pre-polish head `500976102fa` was green except macOS startup, where neither job got a runner ("The job was not acquired by Runner of type hosted even after multiple attempts"). That is unrelated to the branch; the same workflow passed on recent `dev` pushes. The run was rerun once. Fork CI on `6cb54696d8d` started with the push and had not reported when this was written.

## Checklist

[`pr_checklist.md`](pr_checklist.md) used `GENERAL.md` only. `WORKFLOW_RELATED.md` was left out: the workflow extraction changes are test helpers and one `data-` attribute, and no workflow behaves differently. All six items passed on `500976102fa`, and again on `6cb54696d8d` after the changes below.

## Changes to the branch

One strengthening round, folded into the existing commits as fixups:

- `test_composite_file_upload` asserts the returned hids are `[1]`.
- `test_target_history_change` asserts that `start_for_uploaded_hids()` raises after `select_target_history()`. That error had no test.
- `test_resolve_component_returns_the_target_for_a_path` compares with literal selectors. It used to compare `resolve_component` with `resolve_component_locator`, which is now defined in terms of it.
- The `extract_workflow_toggle_output_star` docstring says when it raises instead of describing a past regression.
- `workflow_extract.output_rename_confirm` is removed from `navigation.yml`; the output rename goes through `rename_modal_rename` and nothing else used it.

The fixup to the composite commit conflicted twice on the import block of `test_upload_activity.py` during the autosquash; both were resolved by keeping `import pytest` with whichever upload import that commit has.

## Description

[`pr_description.md`](pr_description.md) leads with the README example and the mixin removal. The reviewer checked its claims against the code and found three wrong, all corrected:

- `test_composite_file_upload` did not assert hids (it does now).
- A class listing `UsesUploadActivity` before `SeleniumTestCase` no longer works.
- The #24137 conflict list was from the original head. A trial merge on `6cb54696d8d` conflicts in `cli.py`, `context.py`, `test_context.py` and `test_has_driver.py`.

Highlighted sentences answer three likely misreadings: that this adds gxui, that it is a 1,000-line rewrite, and that it changes what tests check.

## Checks on `6cb54696d8d`

- `make format`: nothing to change.
- mypy as CI runs it (`cd lib && mypy . ../test`): no issues in 2761 files.
- `test/unit/selenium/test_navigation_components.py`: 11 passed.
- E2E under Playwright: `test_composite_file_upload`, `test_target_history_change` and all 14 tests in `test_workflow_extraction.py` passed.

Not done:

- Nothing ran under the Selenium backend (no chromedriver on this host).
- `test_upload_pair` and the rest of the upload suite were not rerun; their code did not change in this round.
- The two `test_dataset.py` failures the hardening debrief left unexplained were not rerun locally. Fork CI's Playwright and Integration Selenium jobs passed on `500976102fa`, which includes them.

## For the galaxy_ui_driver restack

Restack onto `6cb54696d8d`, not `500976102fa`. The hardening debrief's list still holds, plus: `workflow_extract.output_rename_confirm` is gone, so the stack's older copy of `extract_workflow_rename_output` must not come back in a conflict resolution.

## Host note

The `galaxy-playwright` skill's script needs zsh, which this host lacks. The E2E run used a bash port written to the session scratchpad.
