Run via claude-sonnet-5-6. No refactoring of the base branch was performed.

Recommendation: keep the three commits (`924d773d688`, `e0e1e663562`, `f287711456b`) in their current order. No reorder is warranted.

- **Commit 1, the fix.** `upload_activity.panel` and `upload_activity_close()` are new and exist for this fix. They replace no inline code, so there is nothing to split out ahead of it.
- **Commit 2, the clip check.** `assert_not_fully_clipped` is new. Its change to `_assert_pair_in_row` adds an assertion, so it is not behavior-preserving.
- **Commit 3, the upload helper.** Extracting `_upload_and_select_unmatched_fastas()` from the three hand-pairing tests, without the panel closing, is a behavior-preserving refactoring that could go first. I recommend leaving it where it is:
  - The fix does not build on it. The helper does not close the panel, so the swap test's fix is still one added call either way.
  - The helper is small and private to one test class.
  - Moving it first would rewrite all three commits, need a force push to `jmchilton`, and leave the original-scope alt (`924d773d688`, directly on `release_26.2`) no longer matching the branch's first commit.

If an upstream reviewer asks for the extraction first, the order on `origin/release_26.2` would be:

1. Extract `_upload_and_select_unmatched_fastas()` (returns the two names) and use it in `_manual_matched`, `_swapped` and `_show_original`.
2. The current commit 1, with `upload_activity_close()` and its comment after the helper call in `_swapped`.
3. The current commit 2, unchanged.
4. The rest of commit 3: add `_close_upload_panel_to_fit_pair_names()`, use it in `_swapped`, and add it to `_manual_matched`.

The final tree would be the same as `f287711456b`. I did not build or test this order.
