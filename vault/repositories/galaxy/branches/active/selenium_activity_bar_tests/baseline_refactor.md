Run via Fable 5.2 (claude-fable-5-2) at unspecified effort.

No refactoring of the base branch was performed.

The branch is tests and test infrastructure only, and its history already has the shape this step would produce. Read at `9ede342c503` (25 commits on `dev` `83f14d24a3d`); nothing was changed.

## What was checked

The commits fall into four groups, in this order:

| Group | Commits | Content |
| --- | --- | --- |
| Renames | `1b392e9f53d`, `fdd171172d9` | `history_panel_multi_operation_select_hid`; `preferences.activity` to `activity_bar.more`. No behavior. |
| Selectors and helpers | `6fdcf1ec275`, `6cddcefe9d9` | The `activity_bar` selector group, the inert attributes on three Vue components, the `activity_bar_*` helpers and `home_and_wait_for_user`; then `wait_for_path`. |
| Existing tests | `e51b6d0e648`, `0e292c4af58` | Two existing tests moved onto the helpers; `test_logout`'s vacuous assertion fixed and three dead selectors dropped. |
| New tests | `64e2161dc23` to `9ede342c503` | Nineteen commits, one test each. |

- **Each commit stands on its own.** For every commit, the helpers its test files call are defined in `navigates_galaxy.py` or the test file at that commit, and the selectors they use are in `navigation.yml` at that commit. A script checked this over all 25 commits and found nothing missing.
- **Nothing in a test commit belongs earlier.** Three test commits add selectors (`edf190f4e5e` the `history_graphs_panel` group, `0481d673aa0` `history_panel_expand`, `22c5759069d` `about` and `right_panel`). Each arrives with its first user. Moving them into `6fdcf1ec275` would make that commit carry selectors nothing uses until fifteen commits later, and would not help a split.
- **Private test helpers arrive with their first caller** (`_wait_for_listed_ids` in the search test, `_wait_for_more_panel_to_list_as_*` in the per-user test, `_wait_for_multiview_panel` in the panel-and-page test, the width helpers in the resize test).
- **No product refactoring exists to extract.** The client changes are five inert attributes and one comment, all in `6fdcf1ec275`.

The first six commits are already the "infrastructure first" piece of the decompositions in `scope_evaluation.md`, so they can go up as their own PR without any reordering.

## Notes, not acted on

- `c695d6201e2` is titled "Test resizing the Activity Bar's side panel from the keyboard"; its test is `test_resize_left_panel_with_keyboard`. Same thing under two names; a reword is optional.
- `test_challenges_debrief.md` says the branch adds 20 E2E tests. The count at this head is 19: twelve in `test_activity_bar.py`, three in `test_panels.py`, three in `test_masthead.py`, one in `test_tool_form.py`.
