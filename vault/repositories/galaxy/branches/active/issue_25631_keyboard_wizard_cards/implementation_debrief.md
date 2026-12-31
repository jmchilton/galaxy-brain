# Implementation debrief

STATUS: READY. Nine commits on `dev`, head `0fe75c6c231`, pushed.

Wizard cards, items in the selection dialogs and the rows of clickable tables can be reached with Tab and used with Enter or Space. Re-scoped once, from the cards and dialogs to every table with `clickable-rows`; the smaller version is kept in [alts/original_scope.md](alts/original_scope.md).

## What it does

- **Cards:** a new `SelectableCard` serves the import, sample sheet and export wizards. A button lies beside the card's content, because some cards contain links.
- **Tables:** a `GTable` column can set `rowButton`, for all rows or per row. The button lies over the cell and lets the mouse through, so text can still be selected. Data libraries, remote files, workflow search results, a workflow step's jobs, and the admin job, container and dependency tables use it.
- **Selection dialogs:** they use the same button. It and the older folder button now show a focus ring.

## Worth knowing in review

- **"Learn more" on an export card no longer selects that format.** It only opens the link. Easy to restore.
- **"View Job in New Tab" has its own column** in a workflow step's job table, so the row's button is named after the job ID alone.
- **The overlay button now exists three times** (`GCard`, `SelectableCard`, `GTable`), six lines of CSS each. They are on both sides of the `galaxy-ui` package boundary.
- Opening a data library or folder rebuilds the table and drops the focus. Tab still reaches the new rows.

## Tests

- All new browser tests pass on Playwright and Selenium: data library, sample sheet, export wizard and remote files by keyboard. The other three remote files tests pass on both too.
- Some of these first failed on timeouts, while the machine was overloaded or asleep, and passed on a rerun.
- The rest of `test_upload_activity.py` passes on Playwright (13 of 14), run before the last round. `test_multiple_paste_links` fails because a local test file, `2.txt`, is missing.
- The full client suite passed (7,401) before the last change below. The 250 tests in the affected folders passed after it. Type checking and lint are clean. mypy reports one error, in `notification.py`, which the base has too.
- **Last change, after the reviews:** the screenshots showed no visible focus ring on a card that was already selected. The ring is now drawn outside the card's border (`SelectableCard.vue`, CSS only). The sample sheet and export wizard tests were rerun with it; no reviewer has seen it.

## Conflicts

- With the notebook branch, a small one in `framework.py`: both add a Selenium helper. Keep both.
- `issue_25617_sample_sheet_narrow_26_0` changes the wizards too, but conflicts no more with this branch than with `dev`.

## Not done

- "View Job in New Tab" also opens the job's dialog behind the new tab, on `dev` too. One line (`@click.stop`) would fix it.
- Two headers in `RegisterForm.vue` have `role="button"` but can't take the focus.
- The folder buttons in the remote file browser are all named "Open directory".

## Reviews

[Screenshots](screenshot_debrief.md), [normal review](subagents/normal_review.md), [re-scope review](subagents/rescope_review.md), [test challenges](test_challenges_debrief.md), [E2E polish](polish_e2e_tests_debrief.md), [Codex](codex_review.md), [code quality](thermo_nuclear_review.md), [baseline](baseline_refactor.md), [scope](scope_evaluation.md). One subagent ran the last round's test, quality, baseline and scope steps, not one each.

## Snapshot

```
created …/galaxy-brain/vault/repositories/galaxy/branches/active/issue_25631_keyboard_wizard_cards/differential-review/snapshots/20261231T144343Z-hardening-0fe75c6c2314.json
  hardening @ 0fe75c6c2314 vs origin/dev (merge-base e5a2d71a4f28)
  since 20261231T005444Z-hardening-2062fc2b92c5:
    commits: 4 same, 4 rebased, 1 changed, 0 new, 0 dropped
    hunks:   87 carried, 1 changed, 0 new, 0 dropped
    changed 162149604908 Let keyboard users pick the import, sample sheet and export wizard cards (1 differing hunk)
```
