**STATUS: READY** for your review at `a6938e8b179`. Fork CI is green except for macOS startup, which never got a runner. No PR.

You asked for the related bugs to be included, so the branch now also stops pulling people to a page that finishes after they have moved on.

## What it does

- **Opening a notebook or report loads it once.** The second load is what replaced early typing in the issue.
- **Late answers are ignored** once another page or list is open: loads, saves, revisions and lists. Text typed during a save stays unsaved.
- **Copies keep their text, history and invocation**, and new reports start from the editable text.
- **New: finished work no longer pulls you away.** If you have moved on, you stay where you are and get a toast that links to the page. This covers copying a page, creating one from the list, from a runtime report or from the form, and the history panel's notebook button. With the window manager on, that button still opens a window.
- **New: a failed create or copy is always a toast**, never an alert on whichever page is open by then.
- **New: the notebook button keeps the history it was clicked in.** Switching history during the lookup opened one history's notebook under the other's URL.
- **New: a toast's link opens inside Galaxy** instead of reloading it. The library page's "Dataset undeleted. Click here to see it." passed a click handler that was never used; it now links to the dataset.

## Choices

- **"Moved on" means a different URL**, not "the view is gone", because the history panel is always there. Someone who leaves and comes back to the same URL is taken to the page.
- **The toast goes away after about 6 seconds**, Galaxy's default, or when you click it and then cancel. The page is still in its list. I left that alone.
- **Failure titles are uneven** in upper and lower case, as before.

## For the PR description

- **API change:** creating a page with an `invocation_id` keeps the `content` sent. It used to be replaced by the report. `content: ""` now gives an empty page; leaving it out still gives the report.
- **Merging forward:** `release_26.1` merges cleanly; 14 files conflict with 26.2 and 16 with `dev`.
  - **Toasts and the library page:** keep 26.2's side. Its `GToast` already takes `to`, and the library toast already links. `offerLink` in `windowAwareNavigation.ts` then becomes a `Toast.addToast` call with `to`, and `Toast.test.ts` can go.
  - **Page views:** the Extract Workflow button (`427d5ed5947`) has to move from `HistoryPageView` to `PageEditorView`. 26.2 has its own version of the `savePage` fix (`d3ed984bd0f`).
- **Splitting it up:** the [scope evaluation](scope_evaluation.md) lists four ways, written before the last two commits. Those two depend on the rest only through the page views.

## Checked

| What | Result |
| --- | --- |
| Page, store, history button, report and form client tests, on each of the last 10 commits | all passed, 287 at the head |
| Wider client run (history panel, library, invocation views), before the last test additions | 405 passed |
| Client type check, ESLint, Prettier, black, isort, ruff | clean |
| History page API tests | 39 passed |
| Notebook, page and report browser tests (Playwright) | 38 passed; the 2 that need Selenium were left to CI, where the Selenium run passed |
| All five "moved on" cases, failures, unsaved text, switching history and a URL prefix, in a browser with held requests | as intended |

Three browser tests passed only on a second try, because of what earlier checks had left in the test database; see the [screenshot debrief](screenshot_debrief.md).

Reviews since you asked: [the change](subagents/late_navigation_review.md), [the tests](test_challenges_debrief.md). Earlier: [first review](subagents/implementation_review.md), [performance](performance_challenges_debrief.md), [Codex](codex_review.md), [quality](thermo_nuclear_review.md), [review after the re-scope](subagents/rescope_review.md), [history](baseline_refactor.md). Codex, performance and quality weren't repeated for the last two commits.

Fork CI passed at `a6938e8b179`, including Selenium and Playwright. Only macOS startup failed: no macOS runner was ever assigned, as on other branches that day.

## Possible separate issues

None are filed.

- **Edit** does nothing for a notebook shown in a window manager window. Same on the base.
- `Page.to_dict` loads the text of every revision just to list their ids. Not measured.
- `test_page_window_with_embedded_dataset` and `test_display_only_shows_expanded_content` use `datasets["dataset_id"]` where the history dataset's `id` belongs. They pass only while the two happen to match.

```
created vault/repositories/galaxy/branches/active/issue_25616_page_editor_double_load_26_1/differential-review/snapshots/20261230T193534Z-revision-a6938e8b1798.json
  revision @ a6938e8b1798 vs origin/release_26.1 (merge-base 94bdf315bf77)
  since 20261229T225106Z-hardening-892a3b0e2e7b:
    commits: 1 same, 3 rebased, 4 changed, 3 new, 0 dropped
    hunks:   29 carried, 13 changed, 36 new, 10 dropped
    new     fac2c292a81d Baseline tests for creating a report or notebook and for the notebook button
    changed 2f889a6b5eee Keep the content sent when creating a page for an invocation (5 differing hunks)
    changed a3bbbab756c8 Load a notebook only once when opening it (0 differing hunks)
    changed ba428bfc803a Create new and copied pages in the history and invocation they are for (0 differing hunks)
    changed aca612bc48bb Ignore late answers for a page or list that is no longer open (5 differing hunks)
    new     8b3da811748e Open a toast's link without reloading Galaxy
    new     a6938e8b1798 Don't pull people away when a new or copied page is ready
```
