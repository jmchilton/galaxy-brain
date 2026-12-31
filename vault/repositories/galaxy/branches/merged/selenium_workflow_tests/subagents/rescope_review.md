Run via Claude Fable 5.2 at default effort.

# Review of the re-scope changes

The review found nothing blocking and one low-severity point, which I acted on by correcting the delete commit's message. It covered the difference between `selenium_workflow_tests_alt_original_scope` and the working branch.

## Not acted on

- Making the wait for the Delete item survive a replaced card under Playwright. The window is the time a drop-down takes to render, the old code had the same wait outside any retry, and Vue normally reuses the card's element. The commit message now says what the retry does and does not cover.

<details>
<summary>Full review</summary>

**Finding 1, `workflow_delete_by_name` (low severity, reviewer's confidence about 75%).** If the reloading list replaces the card after the drop-down is clicked and before the Delete item shows, Selenium raises a stale-element error from `is_displayed`, which the retry handles. Playwright's `is_visible` returns False for a detached element instead of raising, so the wait times out and the timeout is raised, not retried. The reviewer read this from the Playwright driver and did not run it. It is not a regression.

Checked and found fine:

- `find_element`, `is_displayed` and `click` exist on both element wrappers.
- Looking up the Delete item before opening the menu is safe: `GCard.vue` does not make its drop-down lazy, so the hidden item is always in the card. It would break if the menu became lazy.
- A retry after a partial attempt never toggles the menu twice: an open menu is left alone, a replaced card has a closed menu, and a click on a detached card raises an error the retry handles.
- A `_wait_on` timeout is raised and not retried, as before the change.
- `invocations.report_component` matches on the `workflows/invocations/report` route: `InvocationReport.vue`'s root is the marked `Markdown`, whose single root element takes the attribute, with each section a `.markdown-component` under it. A report with images has several; both backends wait on the first, as the old selector did.
- Each of the three commits stands alone: the helper and selectors it uses exist at that commit, and the messages are accurate apart from finding 1.
- The unit test passes, ruff and black are clean, and `workflow_delete_by_name` has two callers, neither using a return value.

</details>
