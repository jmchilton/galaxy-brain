# Implementation debrief

**STATUS: READY.** The branch is twenty commits on `dev` (`bdcf3575aba`), head `34860e93198`, pushed to `jmchilton`: eight commits of test-helper refactors and test hooks, then twelve E2E tests, one per commit. Every test passes under Playwright. The Selenium backend has not run (the host has no chromedriver) and CI has not run.

## What it is

Four tests extracted from `galaxy_ui_driver`, then two scope expansions that John accepted in advance through `gx_standing`:

- **Extraction:** inactive user's upload fails with the activation error; paste with Spaces→Tabs; several local files in one selection; archive the current history.
- **First expansion** ([re-scope debrief](implementation_rescope_debrief.md)): paste without POSIX line conversion; gzipped upload with Auto-decompress off; Spaces→Tabs on one of several pasted links; defer every pasted link from the table header; remote file with row metadata; unarchive; archived history set as current shows the notice. Plus remote-row test ids, header toggle-all ids, and one Histories navigation helper.
- **Second expansion:** deferring a file from a remote file source.

The third [scope evaluation](scope_evaluation.md) recommends keeping the branch as implemented. Earlier states are the alts [`original_scope`](alts/original_scope.md) and [`first_expansion`](alts/first_expansion.md).

Product code changes are test ids, one `data-description`, and the stock `core.deferred` tour's component reference.

## Choices

- **Base versions of the helpers won.** The four cherry-picks were adapted to `upload_activity_helpers.py` and `navigates_galaxy.py` as merged in #25559; nothing only `gxui` uses came along.
- **Row options are found by test id, not table position.** `row_option_checkbox` / `_label` replace the paste-links-only Deferred targets; the stock tour is updated in the same commit, because Galaxy resolves tour targets at startup and would not start otherwise.
- **Metadata is applied by the upload item** (`apply_metadata`), with one setter per option.
- **`UrlUploadContext`** holds what paste links and remote files share: reading each row's Deferred checkbox to know which state to wait for.
- **Archive tests set up through the API** where the UI is not what they test, and read `archived` through the API.
- **Two one-second sleeps exist for screenshots only:** the one moved into `upload_screenshot_when_startable`, and a new one before the unarchive toast screenshot.

## Hardening

Three rounds; rounds one and two are in `earlier_drafts/`. Round three was sized to the one-test delta: the full-branch quality review, test challenge and polish from round two stand for the unchanged code, and round three covered the delta, with a fresh Codex review, baseline audit and scope evaluation over the whole branch.

- **[Test challenge](test_challenges_debrief.md):** every new test was run with what it exercises broken and failed at its own assertion.
- **[E2E polish](polish_e2e_tests_debrief.md)**, **[Codex](codex_review.md)** (three rounds, twelve findings, eight fixed), **[quality review](thermo_nuclear_review.md)**, **[baseline audit](baseline_refactor.md)** (refactor-first structure holds; each commit stands alone).
- **Branch check:** `make format` changes nothing. mypy adds only untyped-test-function notes of the kind the base already has. prettier and eslint are clean on the touched client files.
- **[Screenshots](screenshot_debrief.md):** 15 recorded.

Last Playwright results: 12 framework and 4 integration tests passed at `9ae53f378dd`; the three archive tests passed again at the final head, which differs only in `test_history_archive.py`. The full `test_uploads.py`, `test_upload_activity.py` and `test_history_archive.py` files (41 tests) last ran in round two.

## Decisions for John

- **PR split.** The scope evaluation lists seven ways to split the twenty commits; none is recommended. The baseline commits come first and can be their own PR.
- **`galaxy_ui_driver`** should drop its four matching commits and take this branch's helpers and selectors when it next rebases.
- **A backport** would need the tour change, since `release_26.2`'s stock tour uses a removed target.

## Observations, not fixed

No product bug that fails a test was found. The full list is under "Observations for John" in the scope evaluation; the main ones:

- Restore and Unarchive share the action id `restore` in `useHistoryCardActions.ts`.
- The staged upload table is wider than its panel at 1280px, so using a row option scrolls the name column out of view.
- The header "Auto-decompress" label is clipped in advanced mode.
- A failed upload shows "100%" beside its error.
- Inline workflow upload panels each render `id="local-file-input"`.
- `set_dbkey` silently does nothing for an unknown build; `UploadItem.remove()` leaves the staged count stale.

Follow-ups are listed in the scope evaluation.

## Snapshot

```
created .../differential-review/snapshots/20261230T013021Z-hardening-34860e931982.json
  hardening @ 34860e931982 vs origin/dev (merge-base bdcf3575aba4)
  since 20261229T223508Z-implementation-4818339b5515:
    commits: 1 same, 2 rebased, 14 changed, 3 new, 0 dropped
    hunks:   32 carried, 12 changed, 8 new, 2 dropped
```
