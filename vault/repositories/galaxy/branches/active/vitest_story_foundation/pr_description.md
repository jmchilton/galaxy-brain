Groundwork for 🔀 #24300 - add Storybook to the client, so reviewers can open a component, watch its test run step by step, and have it checked for accessibility in a real browser.

![Storybook playing a history export test: the wizard on its last step, with each click and check listed below it](screenshots/storybook-wizard-play.png)

This is a client test. Each line under **Interactions** is a step you can click to see the wizard as it was at that point. CI runs the same story in Chromium.

Today a reviewer has to picture that screen from the test code. This is the history export wizard's Zenodo test before and after:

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

The old test passed even if no Zenodo card was shown. The new one fails unless the name is visible on the page. The wizard's tests went from 474 lines to 194, stories included.

***No product code changes, and nothing else has to be converted.*** Unit tests remain the place for logic, request details and timing.

## What you get

| Command, from `client/` | What it does |
| --- | --- |
| `pnpm storybook` | Browse the stories and replay their tests |
| `pnpm test:browser` | Run every story in Chromium, as CI does |
| `pnpm test` | Unit tests only, as before |

A story fails when a step fails, or when it breaks a WCAG 2.2 AA or axe best-practice rule, logs a console warning or error, or calls an API that it didn't mock. Two components are converted as examples: `GDropdownItem` and `HistoryExportWizard`.

***The browser tests block CI from the start.*** They took about 20 seconds on my fork, including installing Chromium, next to 7.5 minutes for the unit tests.

<details><summary>How to read the commits</summary>

Leaving out the lockfile and the copied msw worker, this is 36 files, +1056/−800. The commits read in order:

1. **Readable tests, no Storybook (seven commits).** Guidance in the client README, then small cleanups that follow it: `parseBool`, `UserBeaconSettings`, `Register`, a shared file source factory and `GDropdownItem`.
2. **Test support that a browser can load (three commits).** The Vue warning rules, test router and typed API mocks move out of files that only work inside a unit test run.
3. **Storybook (one commit).** Configuration, API mocking, accessibility checks and docs.
4. **Two examples (two commits).** `GDropdownItem` and `HistoryExportWizard`.
5. **CI (one commit).**

</details>

<details><summary>Why Storybook, and not only Vitest's browser mode?</summary>

Browser mode alone would run the same checks in Chromium, but a reviewer would still have only the code to look at. With Storybook the setup has a name and can be opened, and unit tests can mount the same story instead of building their own.

</details>

## Risks

Risks are minimal while only two components use it, but going back gets harder as more tests move to stories.

<details><summary>Risk Details</summary>

- Eight new development dependencies, mostly Storybook, have to be kept up to date together with Vite and Vitest. None are shipped to users.
- Tests that moved into stories would have to be rewritten if Galaxy dropped Storybook.
- Developers have to learn a second way to write client tests.
- A new blocking CI step can turn a pull request red for an accessibility problem or a console warning. A story can be marked `todo` for accessibility while a component is being fixed.

</details>

<details><summary>Risk Review Advice</summary>

The main decision is whether Galaxy wants Storybook as part of its client tests. The two example components show what that looks like in practice.

After that, look at what makes a story fail, in `client/.storybook/preview.ts`. Those rules apply to every story written later, and loosening them is easier than tightening them.

</details>

## Context

Needs 🌿[stacked_checkbox_target_size](https://github.com/jmchilton/galaxy/tree/stacked_checkbox_target_size), which fixes the accessibility failure these checks found in the export wizard. Part of 🔀 #24300, used to run its stories, and base for the wider test cleanup in 🔀 #24038. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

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

The switch spacing became its own branch, so no story needs an accessibility exception. The report also lists ways to split this into smaller pull requests.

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

<details><summary>14 of 23 findings acted on, mostly about stories affecting each other.</summary>

Each story now gets its own router, and requests made while a story loads are checked. Stories also load the design tokens, so accessibility checks see Galaxy's real colours. The report gives reasons for the nine left alone.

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
