Run via Claude Opus 5.6 at high effort.

- [x] What does the user see when it fails? A developer sees "the pair's forward dataset name is clipped out of view" on both backends.
  <details>
  <summary>Evidence</summary>

  - `_assert_pair_in_row` waits for each name to be in the page, then calls `assert_not_fully_clipped`, and only then waits for it to be visible. So Selenium reaches the assertion instead of timing out. The message says which name (forward or reverse) is clipped.
  - The message was seen on both backends in a local run with the swap test's `upload_activity_close()` call removed.
  - Wrong or unswapped names fail with the two names the row shows.
  - If the row has no pair, the test times out on the name's selector.
  - `upload_activity_close()` times out on the Upload panel's selector if the panel is not open, or does not close.
  - `test_is_fully_clipped` compares all nine cases in one dict, so pytest's diff names the wrong ones.
  - One misleading case: a name with no box at all (`display: none`, or empty) is also reported as clipped, because the check only asks whether any area is left. The test does not produce that state today.
  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, the one unit test checks `is_fully_clipped` against a real page in real browsers, with no mocks.
  <details>
  <summary>Evidence</summary>

  `TestClipping.test_is_fully_clipped` runs on `selenium`, `playwright` and `proxy-selenium`. The expected answers follow from the layout in `clipping.html`, not from the script.

  | Not clipped | Fully clipped |
  |---|---|
  | Inside the box | Past the right edge |
  | Partly clipped | Below the bottom edge |
  | Scrolled out of an `overflow: auto` box | By an outer ancestor, while fitting its own parent |
  | Below a box that clips only on x | Under the box's right border |
  | Inside an inline ancestor with `overflow: hidden` | |

  Not covered: clipping past the left or top edge, a `display: contents` ancestor, and an element with no box.
  </details>
- [x] Are baseline tests in their own leading commits (if applicable)? N/A
  <details>
  <summary>Evidence</summary>

  The only new test covers a function the branch adds, so it can't run on the base. It is in the same commit as that function. The swap test already exists on `release_26.2` and fails there under Selenium.
  </details>
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? One swap test comment describes the clipped names, a UI bug that is still open, to explain why the test closes the Upload panel first.
