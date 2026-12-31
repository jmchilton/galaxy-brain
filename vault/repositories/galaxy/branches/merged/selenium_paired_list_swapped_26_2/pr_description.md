Follow-up to 🔀 #25552 - the swap test added there passes under Playwright but fails under Selenium, because the builder hides the pair's names at the test's window size; this makes it pass under Selenium, and fail under Playwright too when the names it reads are hidden.

| Upload panel open, as the test ran | Upload panel closed first, as it runs now (after the swap) |
| --- | --- |
| ![The paired list builder beside the open Upload panel. The paired row shows a drag handle, the swap and unpair icons, and then only the letters FO and RE.](screenshots/pair_row_upload_panel_open.png) | ![The paired list builder with no side panel open. The paired row shows FORWARD 2: becaus and REVERSE 1: thisdoes.](screenshots/pair_row_upload_panel_closed.png) |

The row on the left is a pair of `thisdoesnotmatch.fasta` and `becausethenamesarentalike.fasta`. The pairing worked and both names are in the page, but the Dataset(s) column is 149 px wide and the names start 197 px into it, so nothing of them shows. Selenium counts an element cut off like that as not displayed, and `test_build_paired_list_swapped` times out waiting for the forward name. Playwright's visible check ignores clipping, so the test passed on pull requests, whose browser tests run only under Playwright.

***The hidden names are a real bug that users see, and this PR does not fix it: it changes tests and test helpers only. With a side panel open in a 1280 px window, a pair still shows no dataset names.*** Showing them needs either a wider minimum column with sideways scrolling or a reworked pair cell, which is a design decision, left for a separate change.

What changes:

- **The swap test closes the Upload panel before it opens the builder.** The upload leaves that panel open, and the grid fits its columns once, when it opens. Without the panel the start of each name shows, as on the right.

  ***Closing the panel is a workaround: until the pair cell is fixed, no test checks the names in the narrow layout, and the close calls should be removed when it is.***

- **The swap test now also fails under Playwright if a name is fully hidden.** Before it waits for each name to be visible it calls a new `assert_not_fully_clipped`, so both backends fail with `the pair's forward dataset name is clipped out of view`, where Selenium used to time out without saying why.
- **Seven tests in the file share one upload helper**, `_upload_and_select_pasted(*names)`, in place of six copies of the same paste-and-select lines. The auto match and manual match tests close the panel as well, so their screenshots show names.

***Only the swap test checks for hidden names. The check is a helper a test has to call; Playwright's own visibility waits are unchanged.***

Checked with:

- **The failure on the base.** A [run of the Selenium workflow on `release_26.2`](https://github.com/jmchilton/galaxy/actions/runs/52807733946) has this test as its only failure (1 failed, 266 passed in its half; the other half passed).
- **Selenium with this branch.** The same workflow [run on this branch](https://github.com/jmchilton/galaxy/actions/runs/52843439163) passes in full, the swap test included.
- **Playwright with this branch.** The [Playwright run](https://github.com/jmchilton/galaxy/actions/runs/52843441806) on the same commit passes.
- **The new assertion fails when it should.** Run locally with the swap test's close call removed, both backends fail with the message above.
- **The check itself.** `TestClipping` in `test/unit/selenium/test_has_driver.py` runs it against a fixture page of nine layouts on the Selenium, Playwright and proxied Selenium drivers.

<details><summary>Why the names are hidden, in numbers</summary>

Chrome, 1280 px wide window, `release_26.2`.

- With the Upload panel open the builder's grid is 399 px wide. It scales its columns to fit, and Dataset(s) gets 149 px.
- In a pair's cell the drag handle, two buttons and the `FORWARD 1:` label come first, so the name starts 197 px in. Its container is 7 px wide with `overflow: hidden`.
- The grid fits its columns when it is created. Closing the panel afterwards leaves the column at 149 px, which is why the test closes the panel before it opens the builder.

</details>

<details><summary>What the clip check does</summary>

`is_fully_clipped` in `lib/galaxy/selenium/clipping.py` runs a script in the page. It intersects the element's box with the padding box of every ancestor whose `overflow` is `hidden` or `clip`, one axis at a time, and reports whether nothing is left. An ancestor that scrolls (`auto`, `scroll`) doesn't count, and neither does a partly hidden element. It assumes the element is in normal flow: a positioned element can escape such an ancestor. An element with no box at all, such as one under `display: none`, also counts as fully clipped. It is not a copy of Selenium's displayed rule, which differs at the edges.

</details>

## Merge Forward Advice

We don't predict any conflicts. `test_build_list_of_lists` keeps its inline upload because `dev` changes the line next to it. The scheduled Selenium workflow runs on `dev` only, so it sees this once it is merged forward.

## Risks

Risks are minimal - this change doesn't lock Galaxy into particular difficult to change choices (a two-way door).

<details><summary>Risk Details</summary>

- Three tests (auto match, manual match and swap) now build their pairs with the Upload panel closed, so they no longer run in the layout a user gets right after an upload. `test_build_paired_list_show_original` and `test_build_paired_unpaired_list` still do, but neither checks a pair's names.
- When the pair cell is fixed, the three `upload_activity_close()` calls should be removed. Until then they keep the open bug out of these tests.
- `assert_not_fully_clipped` would report a positioned element (a dropdown or popover) outside an `overflow: hidden` ancestor's box as clipped. Its one caller checks text in normal flow, and the docstring says so.

</details>

<details><summary>Risk Review Advice</summary>

The choice to look at is closing the panel in the tests when the cell could be fixed. We took it because the fix is a design decision and the test fails under Selenium now. The other is where the clip check lives: it is an assertion one test calls, not a change to what "visible" means for every Playwright wait. Making the Playwright driver treat a fully clipped element as hidden, as Selenium does, would cover every test, and is better tried on `dev` with a full run of the suite.

</details>

## Context

Builds on 🔀 #25552, which added the test and the swap fix it covers. Alternative kept on 🌿[selenium_paired_list_swapped_26_2_alt_original_scope](https://github.com/jmchilton/galaxy/tree/selenium_paired_list_swapped_26_2_alt_original_scope) - the first commit only: the selector, `upload_activity_close()` and its one call in the swap test, which is enough for the Selenium run but leaves Playwright passing with hidden names. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All six items pass.</summary>

- [x] What does the user see when it fails? A developer sees "the pair's forward dataset name is clipped out of view" on both backends.
  <details>

  - `_assert_pair_in_row` calls `assert_not_fully_clipped` on each name once it is in the page, before the visible wait, so neither backend's own idea of visible decides the message. It says which name is clipped.
  - Wrong or unswapped names fail with the two names the row shows.
  - `upload_activity_close()` times out on the Upload panel's selector if the panel is not open or does not close.
  - `test_is_fully_clipped` compares all nine cases in one dict, so pytest's diff names the wrong ones.

  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, the one unit test checks `is_fully_clipped` against a real page in real browsers, with no mocks.
- [x] Are baseline tests in their own leading commits (if applicable)? N/A
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? One comment in the swap test describes the clipped names, a UI bug that is still open, to explain why the test closes the Upload panel first.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_paired_list_swapped_26_2/pr_checklist/). Run via Claude Opus 5.6 at high effort.

</details>

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>Keep as implemented: a test fix plus test infrastructure, with no client fix here.</summary>

The three commits could land as one, two or three PRs, and the report lays each split out. Contracting to the first commit alone would leave the names guarded only by the weekly Selenium run. Moving the clip check into the Playwright driver would change every visible wait in the suite and conflict with `dev`, which has rewritten those functions, so it is a follow-up for `dev`. A client fix for the hidden names was weighed and left to its own issue.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_paired_list_swapped_26_2/scope_evaluation/). Run via claude-fable-5-2.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>No blocker; four of five findings acted on.</summary>

The test file got one parameterized upload helper in place of two near-copies and the inline uploads, the clip script became a module constant, a pass-through helper was inlined, and the failure message names the forward or reverse name. Not acted on: teaching the Playwright driver's visible waits about clipping, for the reasons under Scope Evaluation.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_paired_list_swapped_26_2/thermo_nuclear_review/). Run via claude-fable-5-2.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>The clip check had no test that reached its failing side, so it got a driver unit test.</summary>

The swap test only calls the check when the names show, so a check that always passed would have left every run green. The check moved into `is_fully_clipped`, with a fixture page and a test on all three driver configurations. Not acted on: asserting names in the manual match test (the swap test checks the same state), and uploading through the API (the Tools panel is open by default, so it would not avoid the narrow grid).

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_paired_list_swapped_26_2/test_challenges_debrief/). Run via claude-fable-5-2.

</details>

### ✅ Second Frontier Model Review

<details><summary>Three findings: one fixed, one taken, one refuted.</summary>

Fixed: the clip check used each ancestor's border box, and `overflow: hidden` clips at the padding edge. Taken: the auto match test's screenshot showed no names, so it closes the panel too. Refuted: deriving the uploaded hids from the history, since every caller starts from a new history.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_paired_list_swapped_26_2/codex_review/). Run via gpt-6.2-sol at high effort.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>No reorder: the fix does not build on the helper refactor.</summary>

The first two commits add new helpers that replace no existing code. The third is the upload helper; it could go first, but the fix is one added call either way, so the order stays fix, guard, cleanup.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/selenium_paired_list_swapped_26_2/baseline_refactor/). Run via claude-sonnet-5-6.

</details>

## How to test the changes?
- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).

## License
- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
