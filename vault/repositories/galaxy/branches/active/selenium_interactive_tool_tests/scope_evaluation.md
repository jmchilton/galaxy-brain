Run via Claude Fable 5.2; effort inherited from the coordinating session.

# Scope evaluation (round 3)

**Recommendation: keep the scope as implemented.** Do not make a third expansion, and do not contract. Every remaining candidate is either already covered by Vitest, needs a new test tool and a third real job, or is blocked on a recorded bug, and the branch is already at the size where one more test costs the reviewer more than it protects. The command palette and Explore tab tests belong here: both features only exist with `interactivetools_enable`, which only this branch's base class turns on.

This was a read-only evaluation of the committed branch at `abd340b0fa3` (24 commits on `origin/dev`, 891 lines added and 169 removed in 17 files). Nothing was run.

If John wants a third expansion anyway, the order is in "If a third expansion is made" below; only its first item comes close to the bar.

## Possible Decompositions

Not a recommendation to split. Three facts shape every option:

- All helpers, selectors and client attributes are in the first three commits. Each of the other 21 commits touches exactly one test file, so any subset of test commits can follow the helper commits without rewriting them.
- The selectors commit (`f75c234a0e4`) holds the selectors for every surface. A first PR that leaves tests out carries a few selectors nothing uses yet, unless that commit is split.
- The last commit (`abd340b0fa3`, SSE rerun) needs `428baeca647` and the two live update tests (`568772a1cb3`, `9f2ff62570f`).

| Group | Commits | Added lines |
|---|---|---|
| SSE base class | `428baeca647` | 67 (79 removed) |
| Entry point stubs | `935c073e717` | 176 (79 removed) |
| Selectors, helpers, inert attributes | `f75c234a0e4` | 171 |
| First expansion's 12 tests | `6140209feec` to `df8f06f402a` | 257 |
| Second expansion's 8 tests | `dd175ddd16f` to `ad486a385a9` | 209 |
| SSE rerun of the live update tests | `abd340b0fa3` | 15 |

1. **One PR**, as it stands: three helper commits, then one test per commit. The sibling extractions landed this way.
2. **SSE refactor first.** `428baeca647` alone: it moves shared settings and waits out of four SSE test files on `dev`, changes no test, and touches nothing the rest of the branch does except `_base_sse.py`. The other 23 commits follow as the second PR. Smallest effort; takes about 150 changed lines of pure refactor out of the main review.
3. **Stubbed core, then the second expansion.**
   - First PR: the three helper commits, the 12 tests from `6140209feec` to `df8f06f402a`, and `abd340b0fa3` moved up behind them. About 690 added lines; this is `selenium_interactive_tool_tests_alt_first_expansion` plus the later helper additions.
   - Follow-up: the eight tests from `dd175ddd16f` to `ad486a385a9`, about 210 lines of tests only.
   - Moving `abd340b0fa3` ahead of `99c46955085` should apply cleanly (different classes in the panel file); not tried.
4. **Interactive Tools pages, then the neighbouring features.**
   - First PR: everything except `304381022d7` (Explore tab) and `ad486a385a9` (command palette).
   - Follow-up: those two tests, 71 lines. To make it self-contained, split the Explore selectors and the `DatasetView.vue` attribute (about 12 lines) out of `f75c234a0e4`.
   - This is the split to use if a reviewer questions those two tests' place; the follow-up still has to sit on the first PR for the base class and the stubs.
5. **Stubbed and launched apart.** `dd175ddd16f` and `de9ae9e1c1b` are the only tests that run a job, and the ones most likely to need tuning on CI. They can be a follow-up of their own, with the `card` selectors and the `ToolEntryPoints.vue` attribute split out of `f75c234a0e4` if wanted.

Options 2 and 3 combine: SSE refactor, stubbed core, second expansion.

## Scopes considered

### A. As implemented (recommended)

Twenty test methods in three files and five classes, with the two live update tests collected again under SSE: the activity panel, the list page, the display page in four states, the history item, a real launch from the tool form with its card, the dataset view's Explore tab, a job with two entry points, and the command palette's `it:` scope.

| Pros | Cons |
|---|---|
| <ul><li>Every page that shows interactive tools has a browser test, and each state a stub or the sleeping tool can reach is covered</li><li>Still what John asked for: about 520 of 891 added lines are tests, the rest helpers, selectors and about 50 lines in six client components for inert attributes</li><li>Reviewed, challenged and polished at this size; another round restarts that</li><li>Two product bugs found and recorded</li></ul> | <ul><li>24 commits and five Galaxy startups is a long review for one PR</li><li>The card's grid for several entry points has no browser test</li><li>Two tests run under polling only, waiting on a recorded bug</li></ul> |

### B. Third expansion: the card's grid, with a new test tool

A container-free copy of `interactivetool_two_entry_points` that sleeps, launched from its form: the card shows "1/2 active" and then one link per entry point, and the output dataset's single stop button ends both.

| Pros | Cons |
|---|---|
| <ul><li>The only state of `ToolEntryPoints.vue` with no browser test</li><li>Makes the two entry point case real; today's sibling test is a stub</li><li>Takes the history item candidate with it at no extra launch</li></ul> | <ul><li>A new tool in `sample_tool_conf.xml` shows in every test toolbox, the palette's and the panel's lists included</li><li>A third real job, with a 45 second and a 30 second wait</li><li>Vitest already covers the grid's links and its disabled entries</li><li>Adds a fourth kind of file to a branch a reviewer reads as tests and selectors</li></ul> |

<details>
<summary>Details</summary>

- **Size.** About 25 lines of tool XML, one line of tool conf, 45 lines of test, two or three selectors. The `multiple` value of `data-entry-point-card-state` is already there.
- **What Vitest has.** `ToolEntryPoints.test.ts`: "links each grid entry to its target in a new tab when all entry points are active" and "disables inactive grid entries and notes that some sessions are not active". The browser test would add that a real job's two entry points reach the card, which the single entry point launch test already shows for one.
- **Do not assert.** Which entry point the history item's View opens (`entryPointsForHda(...)[0]`), or the activity count for the job.
- **Why it misses the bar.** The gain over Vitest plus the existing launch test is one branch of a template; the cost is permanent toolbox noise and the slowest kind of test on the branch.

</details>

### C. Third expansion: small additions on existing surfaces

The Explore tab's "via conversion" and "select dataset in form" rows, the palette's Stop action, the history item of a stubbed job with two entry points.

| Pros | Cons |
|---|---|
| <ul><li>No new tool, class or job; 20 to 30 lines each</li><li>The conversion row would exercise the real datatype mapper</li></ul> | <ul><li>Each is a Vitest case already: `DatasetExplore.test.ts` ("shows conversion and no-prefill hints", "opens the tool form without preselection..."), `interactiveTools.test.ts` ("stops a running tool through the secondary action")</li><li>The palette's Stop needs a new selector on a shared component and may behave differently on the two backends</li><li>The history item's entry point choice is arbitrary, so the two entry point test could assert little the sibling test does not</li><li>Three more commits for a reviewer, each a variation on a test already there</li></ul> |

### D. Contract: move or drop the palette and Explore tab tests

Take `ad486a385a9` and `304381022d7` off the branch, for a command palette or dataset view branch.

| Pros | Cons |
|---|---|
| <ul><li>The branch would be only pages that show running tools</li><li>71 fewer lines of tests, about 12 of selectors</li></ul> | <ul><li>No other home: `test_command_palette.py` and the dataset view tests run in the main suite without `interactivetools_enable`, so neither feature renders there</li><li>Any other branch would need this one's base class, and the palette test its stubs, or pay for another Galaxy start</li><li>Both are the only browser coverage of features that shipped with Vitest only</li><li>The Explore test was red-checked and found the prefill worth pinning</li></ul> |

<details>
<summary>Details</summary>

- **They belong here.** The gate is the reason. A test of a feature that needs a setting goes in the integration class that sets it, and this branch owns that class. If a reviewer disagrees, decomposition 4 moves them to a stacked follow-up without losing them.
- **Placement.** The palette test sits in `TestInteractiveToolsListSeleniumIntegration`, whose name does not describe it; the class docstring already says so. A class of its own would cost a Galaxy start for one test.

</details>

### E. Contract: drop the thinnest tests

Remove tests that add least over Vitest or over a neighbour.

| Pros | Cons |
|---|---|
| <ul><li>`test_launched_interactive_tool_card_links_to_list` runs a second real job to click one link; its other assertion, a Starting row on the list page, is `list_starting_then_running`'s</li><li>`test_interactive_tools_list_search` overlaps `InteractiveTools.test.js` ("filters the table with the search GFormInput")</li></ul> | <ul><li>Saves 27 lines; the review cost is in the helpers, not here</li><li>The card's link is not covered anywhere else, and the test cannot be folded into the launch test without losing that test's card assertions after the stop</li><li>The list search test checks the status column filter against a real row, which Vitest's does not</li></ul> |

Not recommended. If a reviewer objects to run time, `de9ae9e1c1b` is the commit to drop: it is the only test whose cost (a job launch) is out of proportion to what it pins.

### Considered and left out

| Candidate | Why not |
|---|---|
| A batch run's card hint ("+N jobs, paginate to view") | Needs several real jobs for one label; `ToolEntryPoints.test.ts` already checks the label |
| List page column sorting | `GTable` behavior, not Interactive Tools |
| A failed stop's message | Nothing forces a failed stop in a browser; `InteractiveTools.test.js` has it |
| API tests on the stubs in `test/integration` | Valuable, since the Docker-bound API tests do not run on CI, but a different suite and CI job; a branch of its own that shares the stub |
| Stopped-elsewhere and sibling tests under SSE | Fail until `sse_entry_points_stale_after_stop` is fixed; move both into the live updates class with that fix |
| A Starting tool's dataset View and display page message | Would assert `starting_interactive_tool_no_target_ui`; add with its fix |

## If a third expansion is made

In order; stop after the first unless John asks for more.

1. **The card's grid** (scope B), ending with the history item's stop so the two entry point history case rides along. One tool, one test.
2. **The Explore tab's conversion and no-prefill rows**, as one test. Check first which existing test tools produce each row; that was not verified here.
3. **The palette's Stop action**, only if the secondary action can be triggered the same way on Selenium and Playwright.

The API tests should be proposed as a separate branch either way.
