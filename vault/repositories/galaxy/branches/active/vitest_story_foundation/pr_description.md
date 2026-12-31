Groundwork for 🔀 #24300 - make client tests something a reviewer can watch, instead of a screen to picture from the code.

[Slides: client testing and review time](https://jmchilton.net/slides/client-testing/#/4)

![Storybook playing a history export test: the wizard on its last step, with each click and check listed below it](screenshots/storybook-wizard-play.png)

This is a client test. It runs in Storybook, a page you start locally that shows components on their own, with mocked API responses and no Galaxy server. Each entry on the left is a *story*: one component in one state, often with a test that clicks through it. Each line under **Interactions** is a step you can click to see the wizard as it was at that point. CI runs the same stories in Chromium and checks them for accessibility.

***This pull request moves only 20 tests onto stories, for two components, and that alone wouldn't justify adding Storybook.*** It is the smallest piece that can be reviewed and merged on its own. The full value shows in #24300, which does the same for 100 story files.

## Our client tests are too much work to review

Small client fixes arrive with much larger tests. #23995 stopped unnecessary datatype requests and #24141 spaced out API retries. Each changed about three times as many lines of tests as of client code. Before judging the fix, a reviewer has to rebuild the screen in their head from API fixtures, store setup, mocks and timing helpers.

Some of that setup exists only because unit tests don't run in a browser. #23910 changed one CSS selector so a popover would stop overflowing. Its 50-line test reads the Vue file, compiles the styles, injects them and checks a width. A reviewer has to understand all of that, and still can't see whether the popover fits.

Agents make this worse. They write long tests quickly, and a person still has to read every one. Shared fixtures and helpers shorten the reading—that is what #24038 does—but they don't show anyone the screen.

## A story shows the reviewer the screen

Here is another of the wizard's tests, before and after:

```ts
// before
it("should prioritize user-defined Zenodo over default Zenodo", async () => {
    server.use(
        http.get("/api/remote_files/plugins", ({ response }) => {
            return response(200).json([ZENODO_PLUGIN, USER_ZENODO_PLUGIN]);
        }),
    );
    const wrapper = await mountHistoryExportWizard();
    // Navigate to destination step
    const nextButton = wrapper.find(selectors.nextButton);
    if (nextButton.exists()) {
        await nextButton.trigger("click");
    }
    const zenodoCard = wrapper.find('[data-history-export-destination="zenodo-repository"]');
    if (zenodoCard.exists()) {
        // Should show user-defined Zenodo label
        expect(zenodoCard.text()).toContain("My Zenodo");
    }
});

// after
export const PrefersUserZenodo: Story = {
    parameters: fileSources([zenodo, userZenodo]),
    play: async (context) => {
        await context.step("Keep the default format", () => next(context));
        await expect(await context.canvas.findByText("My Zenodo")).toBeVisible();
    },
};
```

The old test passed even if no Zenodo card was shown. The new one fails unless the name is visible on the page. Ten of the wizard's 14 old tests skipped a click or a check like this when an element was missing. The wizard's tests went from 474 lines to 194, stories included.

***Everything those 14 tests checked is still checked, except two markup details:*** an input's CSS class, and the attribute that the Selenium export tests use to pick a format.

***Stories don't replace the Selenium and Playwright tests, which run against a real Galaxy server.*** Unit tests remain the place for logic and for anything a user can't see.

## The full value is in #24300

https://github.com/user-attachments/assets/4f4e55c9-bc1e-4555-8a96-87fb65d47b4d

| | This pull request | #24300 |
| --- | ---: | ---: |
| Story files | 2 | 100 |
| Stories | 10 | 593 |
| Browser test time in CI | about 10 seconds | 1 min 43 s |
| Accessibility exceptions | 0 | 0 |

At that size the stories find problems in Galaxy itself. In December, 131 of 591 failed the accessibility and console checks used here. Nearly all of the causes were in the client, and #25547 and #25554 fixed them. Using Galaxy's real error responses also showed that a refused account deletion never explains why (#24532, still open).

They also catch mistakes the old tests missed. We broke `ScrollList` on purpose so that it loaded the first page over and over. Its old unit test still passed, and the stories failed. #24300 has more of these examples.

Nobody has measured how much review time this saves. The case is that a reviewer can now look.

***No product code changes here, and merging this doesn't commit Galaxy to the 600-file conversion in #24300.*** Existing tests can stay as they are.

## Try it

From a Galaxy clone, with no Galaxy server to start:

```sh
git fetch https://github.com/jmchilton/galaxy.git vitest_story_foundation
git worktree add --detach ../galaxy-stories FETCH_HEAD
cd ../galaxy-stories/client
pnpm install
pnpm storybook
```

Then open [this wizard test](http://localhost:6006/?path=/story/history-export-historyexportwizard--suggests-remote-file-name), select the **Interactions** tab, and click any step to see the wizard at that moment. To browse all 593 stories, fetch `vitest_story_play` instead.

| Command, from `client/` | What it does |
| --- | --- |
| `pnpm storybook` | Browse the stories and replay their tests on your machine (there is no hosted copy) |
| `pnpm test:browser` | Run every story in Chromium, as CI does |
| `pnpm test` | Unit tests only, as before |

## What makes a story fail

A story fails when it doesn't render, a step fails, or it makes a request that nothing mocks, to Galaxy or anywhere else. It also fails on console warnings and errors, as unit tests do, and when axe finds a WCAG 2.2 AA or best-practice problem in its final state. No screenshots are compared.

***The browser tests can turn a pull request red from the start.*** They run in their own job, alongside the unit tests. The stories took 8 to 13 seconds in three runs on my fork, next to 7 to 11 minutes for the unit tests. Installing Chromium first took under 30 seconds in two of those runs and 6 minutes in the third, so that step stops after 20 minutes. The job is separate, so it is easy to turn off if it proves flaky.

<details><summary>How to read the commits</summary>

Leaving out the lockfile and the copied msw worker, this is 37 files, +1143/−804. The commits read in order:

1. **Readable tests, no Storybook (seven commits).** Guidance in the client README, then small cleanups that follow it: `parseBool`, `UserBeaconSettings`, `Register`, a shared file source factory and `GDropdownItem`.
2. **Test support that a browser can load (three commits).** The Vue warning rules, test router and typed API mocks move out of files that only work inside a unit test run.
3. **Storybook (one commit).** Configuration, API mocking, accessibility checks and docs.
4. **Two examples (two commits).** `GDropdownItem` and `HistoryExportWizard`.
5. **CI (one commit).**
6. **Changes from review (two commits).** A separate CI job for the stories, and stories that fail on unmocked requests outside `/api/`.

</details>

<details><summary>Why Storybook, and not only Vitest's browser mode?</summary>

Browser mode alone could run the same steps in Chromium, but a reviewer would still have only the code to look at. A story can be opened by name, and unit tests can mount it instead of building their own setup.

</details>

## Risks

Risks are minimal while only two components use it, but going back gets harder as more tests move to stories.

<details><summary>Risk Details</summary>

- Eight new development dependencies, six of them for Storybook, have to be kept up to date together with Vite and Vitest. They aren't in the built client, but everyone who builds it installs them: about 80 MB more in `node_modules`.
- Tests that moved into stories would have to be rewritten if Galaxy dropped Storybook.
- Developers have to learn a second way to write client tests.
- A new blocking CI step can turn a pull request red for an accessibility problem or a console warning. Marking a story `todo` while its component is fixed hides every accessibility problem in that story, not only the known one.
- Accessibility results can vary if a page is still changing when it is checked. Two CI runs of an earlier #24300 commit disagreed on three of 585 stories. This branch has since tightened the wait before the check.
- Story files share the browser's storage, so one can affect another. It has happened once in #24300: a recently used tool saved by one file's stories broke a story in another. That story now clears it first.

</details>

<details><summary>Risk Review Advice</summary>

The main decision is whether Galaxy wants Storybook as part of its client tests. Judge that from #24300. The two components here show how a single test changes.

After that, look at what makes a story fail, in `client/.storybook/preview.ts`. Those rules apply to every story written later, and loosening them is easier than tightening them.

</details>

## Context

Builds on 🔀 #25547, which the wizard's stories need to pass their accessibility check, and 🔀 #25554. Part of 🔀 #24300, and the base for the wider test cleanup in 🔀 #24038. Both are rebased onto this. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All six items pass.</summary>

- [x] What does the user see when it fails? The developer sees the failing assertion, console messages or axe violations in the terminal and the CI log; unmocked API requests are logged even when the play itself fails.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes.
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, the ten commits before Storybook only change existing tests, their support code and the README.
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? One README line mentions ids left over from Jest, because several tests still have a `vi.mock("app")` that mocks nothing.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/vitest_story_foundation/pr_checklist/). Run via claude-opus-5-6 at high effort.

</details>

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>Space the export switches and mention stories in the developer docs; both are done.</summary>

The switch fix became its own branch, which also covers other stacked controls, so no story needs an accessibility exception. The report also lists ways to split this into smaller pull requests.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/vitest_story_foundation/scope_evaluation/). Run via claude-opus-5-6 at high effort.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>Storybook and its browser tests ran on different Vite configurations; now they share one.</summary>

A component with an inline template passed its test but was blank in the built Storybook. The helper that mounts stories in unit tests also got smaller, by relying on Storybook and the existing <code>mount()</code>.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/vitest_story_foundation/thermo_nuclear_review/). Run via claude-opus-5-6 at high effort.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>Stories now fail on Vue warnings, as unit tests already did.</summary>

Before, a story with a Vue warning passed. The wizard tests also gained a check that the chosen format is exported, and lost three stories that all showed the same first step.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/vitest_story_foundation/test_challenges_debrief/). Run via claude-opus-5-6 at high effort.

</details>

### ✅ Second Frontier Model Review

<details><summary>14 of 23 findings acted on, several about one story affecting the next.</summary>

Each story now gets its own router, and requests made while a story loads are checked. Stories also load the design tokens, so accessibility checks see Galaxy's real colours. Of the nine left, the duplicate configuration mock was removed in a later review; the report gives reasons for the rest.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/vitest_story_foundation/codex_review/). Run via gpt-6.3-astra at high effort.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>Three refactoring commits now come before Storybook.</summary>

They split up the shared unit test support, so the Storybook commit changes little existing code.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/vitest_story_foundation/baseline_refactor/). Run via claude-opus-5-6 at high effort.

</details>

## How to test the changes?
- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).
- [x] Instructions for manual testing are as follows:
  1. In `client/`, run `pnpm install`, then `pnpm storybook`, and open <http://localhost:6006>.
  2. Open **History / Export / HistoryExportWizard / Suggests Remote File Name** and step through the **Interactions** panel.
  3. Run `pnpm exec playwright install chromium` once, then `pnpm test:browser`.

## License
- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
