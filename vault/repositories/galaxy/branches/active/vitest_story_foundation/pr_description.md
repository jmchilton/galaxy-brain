Groundwork for 🔀 #24300 - add Storybook to the client, so a reviewer can see what a component test does instead of picturing it from the code.

![Storybook playing a history export test: the wizard on its last step, with each click and check listed below it](screenshots/storybook-wizard-play.png)

This is a client test in Storybook, a page you run locally that shows components on their own, with mocked API responses and no Galaxy server. Each entry on the left is a *story*: one component in one state, often with a test that clicks through it. Each line under **Interactions** is a step you can click to see the wizard as it was at that point. CI runs the same stories in Chromium and checks them for accessibility.

Without it, a reviewer has to picture those screens from the code. Here is another of the wizard's tests, before and after:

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

The old test passed even if no Zenodo card was shown. The new one fails unless the name is visible on the page. Ten of the wizard's 14 old tests skipped a click or a check like this when an element was missing.

***Everything those 14 tests checked is still checked, except two markup details:*** an input's CSS class, and the attribute that the Selenium export tests use to pick a format. The tests went from 474 lines to 194, stories included.

***No product code changes, and merging this doesn't commit Galaxy to the 600-file conversion in #24300.*** Existing tests can stay as they are.

***Stories don't replace the Selenium and Playwright tests, which run against a real Galaxy server.*** Unit tests remain the place for logic and for anything a user can't see.

## What you get

| Command, from `client/` | What it does |
| --- | --- |
| `pnpm storybook` | Browse the stories and replay their tests on your machine; there is no hosted copy |
| `pnpm test:browser` | Run every story in Chromium, as CI does |
| `pnpm test` | Unit tests only, as before |

To try it from a Galaxy clone, with no Galaxy server to start:

```sh
git fetch https://github.com/jmchilton/galaxy.git vitest_story_foundation
git worktree add --detach ../galaxy-stories FETCH_HEAD
cd ../galaxy-stories/client
pnpm install
pnpm storybook
```

Then open [this wizard test](http://localhost:6006/?path=/story/history-export-historyexportwizard--suggests-remote-file-name), select the **Interactions** tab, and click any step to see the wizard at that moment.

A story fails when it doesn't render, a step fails, or it makes a Galaxy API request that nothing mocks. It also fails on console warnings and errors, as unit tests do, and when axe finds a WCAG 2.2 AA or best-practice problem in its final state. No screenshots are compared. Two components are converted as examples: `GDropdownItem` and `HistoryExportWizard`.

***The browser tests block CI from the start.*** In two runs on my fork they took 20 to 30 seconds, including installing Chromium, next to 6 to 8 minutes for the unit tests. The 585 stories in #24300 took 2.5 minutes. The step is six lines in `client-unit.yaml`, so it is easy to turn off if it proves flaky.

<details><summary>How to read the commits</summary>

Leaving out the lockfile and the copied msw worker, this is 36 files, +1061/−804. The commits read in order:

1. **Readable tests, no Storybook (seven commits).** Guidance in the client README, then small cleanups that follow it: `parseBool`, `UserBeaconSettings`, `Register`, a shared file source factory and `GDropdownItem`.
2. **Test support that a browser can load (three commits).** The Vue warning rules, test router and typed API mocks move out of files that only work inside a unit test run.
3. **Storybook (one commit).** Configuration, API mocking, accessibility checks and docs.
4. **Two examples (two commits).** `GDropdownItem` and `HistoryExportWizard`.
5. **CI (one commit).**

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
- Accessibility results can vary if a page is still changing when it is checked. Two CI runs of the same #24300 commit disagreed on three of 585 stories. This branch has since tightened the wait before the check.

</details>

<details><summary>Risk Review Advice</summary>

The main decision is whether Galaxy wants Storybook as part of its client tests. The two example components show what that looks like in practice.

After that, look at what makes a story fail, in `client/.storybook/preview.ts`. Those rules apply to every story written later, and loosening them is easier than tightening them.

</details>

## Context

Needs 🌿[stacked_checkbox_target_size](https://github.com/jmchilton/galaxy/tree/stacked_checkbox_target_size), without which three of the wizard's stories fail their accessibility check. The branch also sits on 🌿[fix_client_a11y_warnings](https://github.com/jmchilton/galaxy/tree/fix_client_a11y_warnings), which the later stories need but these don't. Part of 🔀 #24300 and the base for the wider test cleanup in 🔀 #24038; both will be rebased onto this. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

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
