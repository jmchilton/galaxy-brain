# Debrief

Recommendation: post. Prepared 2027-01-01 against `dev` `83f14d24a3d`; the files involved are unchanged on `origin/dev` that day.

## Reproduced

In Chromium with [`reset_probe.py`](reset_probe.py), logged in as new users, against the `selenium_activity_bar_tests` dev server. That branch does not change the store.

| Run | After reset 1 | After reset 2 |
|---|---|---|
| Main bar, Libraries | shown | **hidden** |
| Main bar, page reloaded before reset 2 | shown | shown |
| Main bar, `restore()` patched in the browser only | shown | shown |
| Workflow editor, Download | shown | **hidden** |
| Workflow editor, patched | shown | shown |

After the failed reset, a reload alone leaves Libraries hidden, because that state was saved; one more Reset then works.

## What changed from the raw draft

- Raw's untested guess about reloading is confirmed.
- The workflow editor is confirmed, not only read.
- Raw's "other code reading `defaultActivities` sees the user's changes" is left out: the other reader found, the command palette, does not use `visible`.

## Not verified

- 24.2 to 26.2: the same `restore()` and hide code by reading, not run.
- The workflow editor recomputes its defaults when the workflow changes, which hides the bug there: by reading only.

## Review

One round. It confirmed the cause, the history and #18469, and found no duplicate or open fix. It narrowed the title and opener to hidden items (a second Reset still restores order and removed items), corrected the claim that a reload alone fixes it, and added the workflow editor caveat.
