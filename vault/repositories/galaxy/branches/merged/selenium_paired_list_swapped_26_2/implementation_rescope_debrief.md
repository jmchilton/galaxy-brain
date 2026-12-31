# Re-scope debrief

The first scope evaluation ([earlier_drafts/1/scope_evaluation.md](earlier_drafts/1/scope_evaluation.md)) recommended a modest test-side expansion, and I took it. The original one-commit branch is kept as `selenium_paired_list_swapped_26_2_alt_original_scope` ([alts/original_scope.md](alts/original_scope.md)).

## Why

The original fix made the test pass under Selenium, but the names were then guarded by Selenium alone, which runs weekly and on dispatch. Playwright, the backend on pull requests, passes with clipped names. That gap is how #25552 merged a test that was red under Selenium.

## What was added

- `NavigatesGalaxy.assert_not_fully_clipped(element, what)`: fails when an element is clipped out of view by an ancestor with `overflow: hidden` or `clip`, on either backend. `_assert_pair_in_row` calls it for both names.
- `_upload_and_select_unmatched_fastas()`: the upload and selection the three hand-pairing tests repeated.
- `_close_upload_panel_to_fit_pair_names()`: the panel-closing step, with the reason in its docstring. The swap test and `test_build_paired_list_manual_matched` call it; the second so that its screenshot shows names.

`test_build_paired_list_show_original` keeps the panel open, so pairing by hand is still tested in the narrow default layout.

## Review

A second normal review ([subagents/rescope_review.md](subagents/rescope_review.md)) found the first version of the clip check stricter than Selenium and the upload helper hiding its side effect. Both are fixed in the commits above.

## Verification after the re-scope

- Local, Selenium and Playwright: the three hand-pairing tests pass (3 passed each).
- Negative check: with the close step disabled, the swap test fails under Playwright with `AssertionError: a paired dataset's name is clipped out of view`. Under Selenium it fails with the original visibility timeout.
- Fork Selenium run on the original scope, [52814383871](https://github.com/jmchilton/galaxy/actions/runs/52814383871): the swap test and every other collection builder test passed. One unrelated failure, `test_dataset.py::test_history_dataset_assign_interval_columns`, which passed in the base run.

## Not taken

- A client fix for the clipped names: no small change shows them in a 399 px grid. It stays with the incubating issue.
- Re-fitting the grid's columns on resize, and suite-wide clip detection in the Playwright driver.
