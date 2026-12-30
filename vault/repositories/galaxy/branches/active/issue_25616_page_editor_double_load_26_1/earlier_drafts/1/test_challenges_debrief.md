Run via Claude Opus 5.6.

Two commits, tests only: `cd76770867f` (store) and `4b145864057` (view). One test was rewritten, two were added, none dropped. No E2E test. The branch is not blocked.

## Decided afterwards

- The copy problem below is fixed on this branch: `createAPage` sets the context too, and the copy test runs for both the edit and the display-only view. A report copied from the editor now also keeps `?invocation_id=` in its URL.
- The "waits for its own answer" test stays with the fix.

## To decide

- **A copy can still land in the wrong history from a display-only view.** Running the new copy test with `displayOnly: true` creates the copy in `history-2`, not `history-1`, and without its invocation. `788c0702105` fixed this only in `PageEditorView.handleEdit`; `HistoryPageView.createAPage` doesn't set the context. The code is unchanged from `release_26.1`, so the bug isn't new. **Create** in the list goes through the same function (read, not run). It needs the window manager on, so that the history panel's notebook button leaves this view open. Not fixed here.
- **"waits for its own answer when a display-only view left a page in the store" passes on the base branch**, because the remount hid the problem there. It guards against a regression this branch would otherwise introduce, and it fails if `openPage` stops clearing the store. I kept it. By the letter of the process it belongs with the baseline tests, but it needs the harness from a later commit.

## Changed

- **Display-only view left before its list arrives**: the test asserted that no request was sent. It now opens the editor afterwards, types, lets the old list arrive, and checks that the text is still there.
- **Added, copying someone else's page** (`PageEditorView.handleEdit`): another history's notebook is resolved through the real store, then the real **Edit** button is clicked. The copy must carry this view's history and invocation.
- **Added, failure of a superseded load**: the late-error branch in `loadPageById` had no test.
- Mocks: the user now comes from `getFakeRegisteredUser`, and `windowAwareNavigation` is mocked only in part.

## Kept as is

- **`mount` and the two Markdown mocks.** I tried `shallowMount` with `PageEditorView` unstubbed, but Vue Test Utils stubs `<script setup>` children whatever `stubs` says. The bug is between parent and child, so both have to be real.
- **`@/api/pages` mocked instead of MSW in the view tests.** They check that a second request does *not* happen. With the mock, `flushPromises` settles that; with MSW it would need a timed wait. The store tests use MSW.
- **The baseline test**: it passes with the base sources.

## No E2E test

- Existing tests in `test_history_pages.py`, such as `test_edit_and_save_page`, already open, type and save. Another one would pass without the fix, because the second answer normally arrives before anyone types.
- Holding a request works only on Playwright (`page.route`, as in `test_sse_reconnect.py`). Selenium has no helper for it.
- With the fix there is no second request to hold, so a Playwright-only test would type, wait, and check that nothing happened. The view test does that with the real components and store, without the wait.
- Not covered by any of this: the real router remounting the view after **Create Report**. Nothing on this branch has been run in a browser.

## Checks

`PageEditor` and `pageEditorStore` vitest: 251 pass. The full client type check passes on `4b145864057`; it needed `NODE_OPTIONS=--max-old-space-size=4500`. ESLint reports no errors, and Prettier is clean.

With the three source files from `release_26.1`, ten new tests fail and the two named above pass. Undoing one part of the fix at a time:

| Undone | Tests that fail |
| --- | --- |
| Context set again in `handleEdit` | copy test |
| Page load started together with the list | list arriving late |
| Store cleared in `openPage` | waits for its own answer |
| List alert hidden in edit mode | fetches once, waits for its own answer, copy test |
| Late errors dropped | superseded failure |

Not tested: `PageEditorView` passing `invocationId` to the store when it mounts. `HistoryPageView` sets the same context right after, so nothing visible depends on it there.
