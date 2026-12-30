Run via claude-fable-5-2.

**Recommendation: keep as implemented.** The three commits fix the Selenium failure at its cause, make the Playwright pull request job fail on the same clipping, and stay a test fix plus test infrastructure. Do not contract. Do not move the clip check into the Playwright driver on this branch (scope C): do it as a follow-up branch on `dev`, where it reuses `lib/galaxy/selenium/clipping.py` and deletes `assert_not_fully_clipped`. No client fix here.

Nothing was run for this evaluation. It is from reading the three commits (`origin/release_26.2...a8c72a684a1`), the driver code and the debriefs.

## Possible Decompositions

The branch adds about 190 lines in 7 files. It could land as one PR or split along its commits. All pieces target `release_26.2`.

One PR (as is): fix, guard, helper.

Two PRs:

1. **The fix** (commit 1, 11 lines): `upload_activity.panel`, `upload_activity_close()`, one call in the swap test. This is the alt branch. It turns the weekly Selenium run green on its own.
2. **The guard and the cleanup** (commits 2 and 3): `clipping.py`, its fixture and unit test, `assert_not_fully_clipped`, its use in `_assert_pair_in_row`, and `_upload_and_select_pasted`. Depends on 1.

Three PRs:

1. The fix, as above.
2. **The guard** (commit 2, 165 lines, 83 of them the HTML fixture). Depends on 1: without the close call the new assertion fails under Playwright.
3. **The upload helper** (commit 3, net -18 lines). It also closes the panel in `test_build_paired_list_auto_matched` and `test_build_paired_list_manual_matched` for their screenshots, so it depends on 1. Independent of 2.

A fourth piece that is not on the branch, the driver change in scope C, would follow on `dev` after 2 has merged forward.

## A. As implemented (recommended)

Close the Upload panel before the builder opens in the tests that read or screenshot pair names; assert on both backends that each name is not fully clipped (`is_fully_clipped` in `lib/galaxy/selenium/clipping.py`, unit-tested on a fixture in all three driver configurations); one parameterized paste-and-select helper for the file.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes the cause, with evidence; no timeout, sleep or loosened assertion</li><li>The pull request backend now fails when the names are clipped, which is the gap that let #25552 merge the test red under Selenium</li><li>The clip logic already sits in the driver package as a free function with a unit test, so scope C can build on it without rework</li><li>`test_build_paired_list_show_original` and `test_build_paired_unpaired_list` still run in the narrow default layout</li><li>Changes behaviour for one test class only; merges cleanly into `dev`</li></ul> | <ul><li>The guard is opt-in: a test has to call `assert_not_fully_clipped`. Other tests can still pass under Playwright on a clipped element</li><li>The script assumes normal flow, which is true for its one caller and stated in the docstring</li><li>The close call is a workaround for a real UI bug that stays open (incubating issue)</li></ul> |

## B. Contract

Two options: the alt branch (commit 1 only), or commits 1 and 2 without the helper refactor.

| Pros | Cons |
| --- | --- |
| <ul><li>Alt: 11 lines, the smallest change that fixes the weekly run</li><li>1+2: drops a refactor that touches seven tests which pass today</li></ul> | <ul><li>Alt: the names are guarded only by Selenium, weekly; a pull request can clip them again and stay green</li><li>1+2: commit 3 removes more lines than it adds, replaces five inline copies of the same block, and was asked for by two reviews and by the left-over recommendation from `backport_24113_icon_listeners_26_2`</li><li>Either loses work that is already written, reviewed and verified on both backends</li></ul> |

Not recommended. If an upstream reviewer wants a smaller PR, the decompositions above give it without dropping anything.

## C. Move the clip check into the Playwright driver (thermo-nuclear finding 3)

Make the Playwright backend treat a fully clipped element as not displayed, as Selenium does, in its visible, clickable and hidden waits and in `is_displayed`; delete `assert_not_fully_clipped` and its call.

| Pros | Cons |
| --- | --- |
| <ul><li>Every test gets the guard without asking for it</li><li>The backends agree on clipping, so a test that is green on a pull request is less likely to be red on Tuesday</li><li>Mirrors `ARIA_DISABLED_SCRIPT`, which closes a difference in the other direction</li><li>Still only test infrastructure</li></ul> | <ul><li>Changes what "visible" means for every Playwright wait in the suite (518 tests, about 1600 wait calls), on the backend that gates every pull request</li><li>The current script is not fit for that job: it assumes normal flow, so a `position: absolute` or `fixed` element (dropdowns, popovers, modals) outside an `overflow: hidden` ancestor's box would be reported clipped. It needs Selenium's containing-block rules first</li><li>Not one change but eight call sites, and the three waits stop being native Playwright waits and become polling loops</li><li>`dev` has already rewritten the same functions (`b7c29a70170`), so a `release_26.2` version conflicts on merge forward, and `dev` has tests that a `release_26.2` run never exercises</li><li>The failing test does not need it, and it would hold a one-line fix for a red weekly run behind a suite-wide verification</li><li>Clipping is one of several differences (Selenium also hides `opacity: 0`); agreement stays partial</li></ul> |

Not recommended for this branch; recommended as a follow-up on `dev`. I weighed this against the instruction to lean toward expansion and the extra room John gave. It is test infrastructure, so it is inside the allowed kind of expansion. What decides it is the size of the blast radius against the value: one known case, already covered by A, against a semantics change for every Playwright wait that would merge forward into a file `dev` has reshaped.

<details><summary>Details</summary>

**Call sites in `lib/galaxy/selenium/` on `release_26.2`:**

- `has_playwright_driver.py`: `_wait_on_condition_visible` (614, 617), `_wait_on_condition_clickable` (631), `_wait_on_condition_invisible` (652, must accept a clipped element as hidden or `wait_for_absent_or_hidden` disagrees with `wait_for_visible`), `assert_selector_absent_or_hidden` (383), `assert_absent_or_hidden` (390), `selector_is_displayed` (417), `is_displayed` (423).
- `playwright_element.py:156`: `PlaywrightElement.is_displayed`.

**How many tests would start failing.** Probably very few from true clipping. The Selenium run on `release_26.2` (fork run 52807733946) had one failure in 267 tests in its chunk, the swap test, and the other chunk passed. Selenium already applies the stricter rule, so no other test in that run waits on a fully clipped element. Three things that run does not cover:

- Tests skipped under Selenium or marked for one backend (11 such markers in `lib/galaxy_test/selenium`).
- False positives where the script and Selenium's own rule differ. Positioned elements are the main one; 82 client files set `position: absolute` or `fixed`.
- Tests on `dev` that are not on `release_26.2`.

**Verification, if it is taken up (on `dev`):**

1. Extend `test/unit/selenium/fixtures/clipping.html` with positioned cases (absolute and fixed children that escape an `overflow: hidden` ancestor, and ones that do not). Add a unit test that, for every fixture element, `is_displayed()` and `wait_for_visible` (short timeout) give the same answer on the `selenium`, `playwright` and `proxy-selenium` parameters. This pins the script to Selenium's rule, not to our reading of it.
2. Full Playwright run on the fork, both shards (`playwright.yaml` runs on push). Compare failures with a run of the base commit.
3. Dispatch `selenium.yaml` on the fork for the same commit. It should be unchanged, since the Selenium driver is not touched.
4. Negative check: with the `upload_activity_close()` call removed from the swap test, it fails under Playwright at the visibility wait with the same shape as Selenium. Then delete `assert_not_fully_clipped`.
5. Compare the Playwright job's wall time before and after; each visible wait gains a script call.

</details>

## D. Client fix for the clipped names

Show a pair's dataset names in a 399 px grid, on this branch, and drop the close call.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes what users see</li><li>The test would then guard the real layout</li></ul> | <ul><li>The first evaluation's arithmetic holds: 197 px of handle, buttons and label come before the name in a 149 px column. No small change fits the names without pushing other columns off screen or redesigning the cell</li><li>`issue_25617_sample_sheet_narrow_26_0` is now READY on `release_26.0` and reshapes the same wizard for narrow windows; a second change to the same grid here would collide with it</li><li>Leaves "test fix plus test infrastructure"</li></ul> |

Not recommended. I found nothing the first evaluation missed. One thing has changed since: the #25617 branch is no longer blocked, so the incubating issue `paired_builder_pair_names_clipped` is best taken up after it merges forward. When the cell is fixed, removing the `upload_activity_close()` calls makes these tests guard the narrow layout on both backends.

## E. Other expansions considered

| Scope | Why not |
| --- | --- |
| Assert unclipped names in `test_build_paired_list_auto_matched` and `_manual_matched`, which close the panel only for a screenshot | The swap test checks the same state; the test challenge pass declined it for the same reason |
| Re-fit the grid's columns when its width changes | A client change that does not fix the cause; belongs with the incubating issue |
| Run this file under Selenium on pull requests | A CI cost decision for upstream |
