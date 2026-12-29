**STATUS: BLOCKED** on one scope decision. The branch works and is tested as it stands, at `892a3b0e2e7`.

## Decide

Should a copy or create that finishes after the user has moved to another page stop pulling them to the new page, and show a message with a link instead? The [scope evaluation](scope_evaluation.md) recommends it, and so do I. It is about 15 lines plus tests in `PageEditorView`, `HistoryPageView` and `InvocationReport`. The bug is older than the branch and not part of the issue.

- **Yes:** the reviews and tests below still apply. Left to do: the change with a test for each of the three places, the client tests and type check, a review of the change, and a browser check.
- **No:** ready for review as it is, once CI is green.

## What it does

- **Opening a notebook or report loads it once**, and no longer loads the list first. That second load is what replaced early typing in the issue.
- **Late answers are ignored** once another page or list is open: loads, saves, revision restores and lists.
- **Text typed during a save stays unsaved.** It was marked as saved without being sent.
- **Copies keep their text, history and invocation.** They could land in the wrong history.
- **New reports start from the editable text**, with embedded directives intact.
- `PageEditorView` now shows every single page, and `HistoryPageView` is the list.

## For the PR description

- **API change:** creating a page with an `invocation_id` keeps the `content` sent. It used to be replaced by the report. `content: ""` now gives an empty page; leaving it out still gives the report.
- **Merging forward:** seven files conflict with 26.2 and `dev`, where `release_26.1` merges cleanly today. The Extract Workflow button (`427d5ed5947`) has to move from `HistoryPageView` to `PageEditorView`, and 26.2 has its own version of the `savePage` fix (`d3ed984bd0f`).
- **Splitting it up:** the scope evaluation lists four ways. The server commit can land first on its own.

## Checked

| What | Result |
| --- | --- |
| Page editor, store, history counter and page form client tests | 264 passed |
| Full client type check, ESLint, Prettier, `make format`, mypy on two of the three changed Python files | clean |
| Page API tests | 92 passed, 2 skipped |
| Notebook, page and report browser tests (Playwright) | 37 passed, 2 need Selenium and were left to CI |
| Opening, creating and copying in a browser, with requests counted | as intended; the base client showed the double load |

CI on the fork had just started at handoff.

Reviews: [first review](subagents/implementation_review.md), [test challenge](test_challenges_debrief.md), [performance](performance_challenges_debrief.md), [Codex](codex_review.md), [quality](thermo_nuclear_review.md), [review after the re-scope](subagents/rescope_review.md), [history](baseline_refactor.md), [screenshots](screenshot_debrief.md). The test challenge ran on the narrow version and wasn't repeated in full: the review after the re-scope checked the new tests by removing the guards they cover.

## Possible separate issues

None are filed.

- `Page.to_dict` loads the text of every revision just to list their ids. Not measured.
- **Edit** does nothing for a notebook shown in a window manager window. Same on the base.

```
created vault/repositories/galaxy/branches/active/issue_25616_page_editor_double_load_26_1/differential-review/snapshots/20261229T225106Z-hardening-892a3b0e2e7b.json
  hardening @ 892a3b0e2e7b vs origin/release_26.1 (merge-base 94bdf315bf77)
  since 20261229T201814Z-implementation-247d956db018:
    commits: 0 same, 0 rebased, 0 changed, 8 new, 5 dropped
    hunks:   1 carried, 2 changed, 49 new, 17 dropped
    new     9bafa68e2c7c Baseline tests for the display-only page view
    new     d396907804b5 Set and clear the open page in one place in the page editor store
    new     23bfff093ea6 Build a notebook's editor URL in one place
    new     54dad9e373b3 Keep the content sent when creating a page for an invocation
    new     7306dd53e8ee Load a notebook only once when opening it
    new     f83c2acc8d3c Create new and copied pages in the history and invocation they are for
    new     90c8aa1c6bea Leave the open page view alone when the notebook button finds a page
    new     892a3b0e2e7b Ignore late answers for a page or list that is no longer open
```
