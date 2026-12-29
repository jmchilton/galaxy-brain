Run via Claude Fable 5.2 at medium effort.

- [x] What does the user see when it fails? A rejected workbook shows a dismissible error alert; a swap, remove or unpair that can't find its row does nothing and shows no message.
  <details>

  - **Swap** (`onSwap`, commit 7): if no row has the id built from the pair's forward dataset, it returns. The row stays as it was and nothing is shown. The only way there is a cell renderer holding a stale pair, and `onRemove` already treats a missing row the same way.
  - **Remove** (`onRemove`, unchanged): a missing row leaves the grid as it is, with no message. The dataset ids are still added to the discarded set.
  - **Unpair** (`onUnpair`, unchanged): a missing row adds the two unpaired rows at the top and leaves the pair row. This is the bug a swapped pair hit before the fix; after it the lookup finds the row.
  - **Workbook upload icon** (commit 4, upstream): a file over 10MB, a drop that is not an XLSX, or a parse error sets `uploadErrorMessage`, shown in the alert above the title. If the hidden input's ref is missing, the click does nothing.
  - **Copy icons** (commit 2, upstream): `copy()` shows a toast on success and a `prompt()` when there is no clipboard API. A rejected `writeText` is not caught, so the user sees nothing.
  - **Remove filter, hide attribute**: local state changes with no failure path.

  The silent paths are all existing behavior on `release_26.2` or upstream code; the branch adds one (`onSwap`'s guard), matching `onRemove`.
  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes.
  <details>

  - Commit 5 clicks the rendered `svg.workbook-upload-helper` and asserts the hidden file input's `click` ran. It goes through the real template and compat config, so it fails without the listener fix.
  - Commit 6 asserts the `on-create` payload (forward and reverse exchanged, second pair untouched and in place) and that an edited identifier survives a swap. Neither names the row id or the `splice`.
  - Commit 7 asserts the grid's row ids after removing a swapped pair and after one of its datasets leaves the history. Both are outcomes a user would hit, and per the notes both fail with the fix reverted.
  - The swap tests call `onSwap` and `onRemove` through the stubbed grid's `context`, because the stub never mounts the cell renderer. The click itself is covered by the upstream `PairedDatasetCellComponent.test.ts` and by the Selenium test.
  - Two tests that did restate the implementation (new row id, new `datasets` object) were dropped during hardening and are not in the diff.
  </details>
- [x] Are baseline tests in their own leading commits (if applicable)? Yes: `463ea263bf2` is test-only and directly precedes the fix, though it is sixth on the branch, not first.
  <details>

  It leads the change it is a baseline for (`3152c491cc3`), which is what the item asks of it. It is not at the front of the branch because the five commits before it were already pushed, and moving it would mean force-pushing over them. It touches one test file that none of commits 1-5 touch, and its diff base is the `release_26.2` blob of that file, so it applies to the base branch alone.

  Commit 5 (`f7d2a113764`) is not a baseline test: it fails on `release_26.2` and passes only after commit 1, so it belongs after the fix it covers.
  </details>
- [x] Are the comments free of excess archeology? Yes.
  <details>

  The new comments say what the code is for: the two-line comment on `onSwap`, three one-line docstrings on test helpers, one Selenium comment ("a swapped pair can still be split up and paired again") and the `_assert_pair_in_row` docstring. The upstream comments in `compat-config.js` and the pair cell's CSS are written the same way. History is kept to the commit messages.
  </details>
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
  <details>

  The closest is "so a swapped pair gets a new row rather than a change in place" on `onSwap`. It names the alternative without saying the code used to do it, and it is there to stop the function being simplified back to an in-place swap, which leaves the row id stale.
  </details>
