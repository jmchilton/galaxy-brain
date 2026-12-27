This RFC includes the Storybook foundation (infrastructure, two migrated tests and a blocking browser CI step), the readability work in #24038, and the story catalog with browser plays and accessibility checks — one commit per component. It targets `dev` to show the complete proposal, so its diff also holds the two fix branches it builds on: #25547 and 🌿[fix_client_a11y_warnings](https://github.com/jmchilton/galaxy/tree/fix_client_a11y_warnings), which repairs what the stories found in the client. All 592 stories pass, with no accessibility exceptions.

[Presentation: client testing and review time](https://jmchilton.net/slides/client-testing/#/4)

https://github.com/user-attachments/assets/4f4e55c9-bc1e-4555-8a96-87fb65d47b4d


- **Review behavior directly.** Open a component state and watch its test run step by step.
- **Reuse setup.** Browse and test the same named scenarios instead of rebuilding them in each test.
- **Test in a real browser.** Exercise styles, focus, scrolling and interactions together in Chromium.
- **Catch accessibility problems.** Check rendered states and find controls by the names users rely on.
- **Make UI changes easier to inspect.** Build a catalog of states for component migrations and future visual regression checks.

Move component setup into Storybook stories and user-visible assertions into browser play functions. A reviewer should be able to open the scenario, see what changes and follow the checks. Keep unit tests for logic, request contracts and controlled timing.

## Try it yourself

It takes a minute or two from a Galaxy clone, and there is no Galaxy server to start:

```sh
git fetch https://github.com/jmchilton/galaxy.git vitest_story_play
git worktree add --detach ../galaxy-stories FETCH_HEAD
cd ../galaxy-stories/client
pnpm install
pnpm storybook
```

With that running, open a test and select its **Interactions** tab. Click any step to see the component as it was at that moment.

- [History export wizard](http://localhost:6006/?path=/story/history-export-historyexportwizard--suggests-remote-file-name): choose a format and a remote destination, then see the file name it suggests.
- [Command palette](http://localhost:6006/?path=/story/commandpalette--turns-scope-into-badge): type a scope and watch it turn into a badge.

The first story takes a few seconds to load. The **Accessibility** tab shows what axe found, highlighted on the component.

To run every story in Chromium as CI does, use `pnpm exec playwright install chromium` once, then `pnpm test:browser`.

<details><summary>Or have your agent set it up</summary>

> Create a worktree of galaxyproject/galaxy from the `vitest_story_play` branch on jmchilton's fork. Read https://github.com/galaxyproject/galaxy/pull/24300 for context, then start Storybook and open the HistoryExportWizard story in my browser.

</details>

## Our tests are too much work to review

Small client fixes routinely arrive with much larger tests. The [datatype request fix (#23995)](https://github.com/galaxyproject/galaxy/pull/23995) and [retry/count fix (#24141)](https://github.com/galaxyproject/galaxy/pull/24141) each carried roughly three times as much test diff as production diff. Before judging the fix, a reviewer has to reconstruct the screen from API fixtures, store setup, mocks and timing helpers. The intended behavior gets buried in the machinery used to test it.

The dataset-edit alert failure in [#24273](https://github.com/galaxyproject/galaxy/issues/24273) is another example. Saving attributes triggered a background refresh that unmounted the Edit tab and lost the alert. Keeping that result visible sounds small, but preparing the fix required a separate PR, [#24297](https://github.com/galaxyproject/galaxy/pull/24297), with **283 added lines of baseline tests**, plus refactoring and a backport. These establish existing behavior before the fix; the refresh investigation also uncovered related problems. Splitting the preparation helps review, but adds another PR to understand before we can fix the original failure.

Some of this machinery exists because our unit environment does not run the UI as a browser does. The [popover-width fix (#23910)](https://github.com/galaxyproject/galaxy/pull/23910) changed one CSS selector and needed a 50-line test that reads the Vue source, compiles and injects its styles, then checks a width cap. The reviewer must understand that workaround as well as the bug, and still cannot see whether the popover fits on screen.

Better fixtures and shared helpers help. They do not make the rendered state visible, and hand-written API responses can describe states the server never sends. Difficult tests can also signal that a component needs better boundaries; an agent can instead generate an elaborate harness around it, leaving a human with two complicated pieces to understand. Generating tests faster does not make them easier to trust.

## Make the scenario visible

A story names a state and owns its setup. A play performs an interaction and checks the visible result in Chromium. Reviewers can inspect the same state the test uses and watch each step succeed or fail.

For the dataset-edit bug, that could mean watching a save alert remain visible through a background refresh, with another scenario showing a failed refresh that preserves existing content. Request-order and race checks would stay in unit tests. Those dataset scenarios are proposed examples, not conversions already in this prototype.

This builds on [#24038's readability work](https://github.com/galaxyproject/galaxy/pull/24038). The prototype spans 100 story files and already exposes behavior hidden by mocks. CI runs every story in Chromium and fails on a broken play, an accessibility violation or a console warning. The case is for clearer, more inspectable tests; review-time savings have not been measured.

```mermaid
flowchart LR
    OLD["Unit test<br/>hand-built mocks and mounts"]
    STORIES["Stories<br/>named states, typed API handlers"]
    PLAYS["Play functions<br/>role and label checks in Chromium"]
    UNIT["Slimmer unit test<br/>mounts the same stories"]

    OLD -->|"setup moves into"| STORIES
    STORIES -->|"what a user can see"| PLAYS
    STORIES -->|"spies, payloads, timing"| UNIT
```

## Stories Make Tests Easier to Review

Moving setup into stories pays off before any play is written. Each test gets shorter: it names a state, acts on it, and checks the result. The setup behind that state sits in the stories file, which a reviewer reads once. They can also open it in Storybook and see the state. The total line count goes up, but the setup is no longer repeated inside every test. The story pass is useful independently of the play pass: some states are useful to browse even when their assertions still belong in unit tests.

### HistoryExportWizard: per-test mocks become a story name

Each test used to start by mocking the file-sources request inline, and guarded every step with `if (exists())`:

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
it("should prioritize user-defined Zenodo over default Zenodo", async () => {
    const wizard = await mountWizard(stories.WithUserAndDefaultZenodo);
    await next(wizard);
    expect(destinationCard(wizard, "zenodo-repository").text()).toContain("My Zenodo");
});
```

The stories file lists the scenarios in four lines:

```ts
export const DownloadOnly: Story = {};
export const WithRemoteFileSource: Story = { parameters: fileSources([posixSource]) };
export const WithZenodo: Story = { parameters: fileSources([zenodo]) };
export const WithUserAndDefaultZenodo: Story = { parameters: fileSources([zenodo, userZenodo]) };
```

This is the story-pass example; on the current play branch the visible check lives in `PrefersUserZenodo`:

```ts
play: async (context) => {
    await context.step("Keep the default format", () => next(context));
    await expect(await context.canvas.findByText("My Zenodo")).toBeVisible();
},
```

The old guarded `expect` could pass with no card on the page. The visible assertion now fails when the label is missing.

### BroadcastsList: a fake clock and random fixtures become two named states

In the story pass, this test dropped its fake `Date`, a builder on top of a random `generateNewBroadcast`, and the request mock it set up on every mount:

```ts
// before
const oneOfEach = () => [
    broadcastBetween("Active", -1000, 1000),
    broadcastBetween("Scheduled", 1000, 2000),
    broadcastBetween("Expired", -2000, -1000),
];
const wrapper = await mountBroadcastsList(oneOfEach());

// after
const wrapper = await mountBroadcastsList(stories.OneOfEach);
```

The timing and broadcasts now live in the stories file. The current play pass goes further: `OneOfEach`, `NoBroadcasts`, `FiltersByState` and `TogglesEveryFilter` check the list and its filter interactions in the browser; the old standalone unit file is gone.

### FormData: prop objects become story names, and `setProps` becomes a real parent

The story pass separates the input state from the controlled-parent behavior:

```ts
// before
const wrapper = createTarget({
    value: { values: [{ id: "hda2", src: "hda" }, { id: "hda3", src: "hda" }] },
    multiple: true,
    optional: true,
    options: defaultOptions,
});
await wrapper.setProps({ value: value_0 });

// after
const { wrapper, setValue } = mountFormData(stories.MultipleDatasets);
await setValue(inputValue([["hda", "hda2"], ["hda", "hda3"]]));
```

The initial stories replace prop objects that each test rebuilt: `SingleDataset`, `OptionalDataset`, `MultipleDatasets` and `NoDatasetsInWorkflowRun`. The shared fixture, the datatypes mock and the store setup moved out of the test. `setValue` goes through a harness that acts as the v-model parent, so a value round-trips the way it does on a tool form. The catalog now also includes dataset/collection selection and batch-linking plays, while serialization and other contract checks remain in units.

## Examples

### ConfigurationMarkdown: the browser runs the real sanitizer

The unit test mocks `sanitizeHtml`, so the mock passes HTML through untouched. The old test could never see what the sanitizer actually allows.

```ts
// before: happy-dom, sanitizer mocked
const wrapper = mountConfigurationMarkdown("the <b>content</b>", true);
expect(wrapper.html()).toContain("<b>content</b>");

// after: a play on the AdminConfigured story, in Chromium
await step("See the storage policy link open in a new window", async () => {
    const link = canvas.getByRole("link", { name: "storage policy" });
    await expect(link).toHaveAttribute("target", "_blank");
    await expect(link).toHaveAttribute("rel", "noopener noreferrer");
});
```

Now, if the `links` profile drops `target` or forbids `<b>`, the play fails, while the old test still passes. The one spy check that needs the mock stays in vitest.

### InstallationSettings: `wrapper.vm` becomes what the user sees

```js
// before
expect(wrapper.vm.installToolDependencies).toBe(true);
expect(wrapper.vm.installRepositoryDependencies).toBe(true);
expect(wrapper.vm.installResolverDependencies).toBe(true);
```

```ts
// after
export const UnchecksDisabledDependencies: Story = {
    parameters: dependencySettings(NO_DEPENDENCY_SETTINGS),
    play: async (context) => {
        await openAdvancedSettings(context);
        await context.step("See every dependency option unchecked", () => expectDependencyOptions(context, false));
    },
};
```

The old config was all `true`, so a hard-coded `true` passed it. The new story turns every setting off, and the play opens the collapsed section the way a user would. Writing that step originally exposed the unnamed collapse toggle ([#24036](https://github.com/galaxyproject/galaxy/issues/24036)). Shared-control fixes have since landed upstream. The current unit file remains for seven newer target-section and emitted-payload regression cases; the display and dependency defaults are checked by plays.

### UserDeletion: real error bodies find a real bug

Stories answer with Galaxy's actual error bodies, not a bare status. When self-deletion is off, Galaxy answers with a 403 status and `err_code` 403004:

```ts
export const SelfDeletionNotAllowed: Story = {
    parameters: { msw: { handlers: { deleteUser: http.delete("/api/users/{user_id}", ({ response }) =>
        response("4XX").json({ err_msg: "…does not allow admins to delete users.", err_code: 403004 }, { status: 403 }),
    ) } } },
};
```

The component checks `error.err_code === 403`, so users get the generic "An error occurred" message and never the one that explains why. That bug is still there ([#24532](https://github.com/galaxyproject/galaxy/issues/24532)); the story records what users see today.

### ScrollList: plays scroll the real list

The unit test mocks `useInfiniteScroll` and calls the loader by hand. The plays scroll the real list page by page, and check the exact row names and "Loaded N out of 50 datasets" after each page. A loader that always fetched from offset 0 returned duplicate pages with the right counts. The old test passed it 10/10, and the plays fail it. The per-scroll timing checks stay in vitest, where a mock makes them deterministic.

### Lint: a realistic story exposed a test baselined on an artifact

The old test linted a detached copy of the workflow before filling the step store. So a wired input looked disconnected, and a January 2026 change had baselined the expectations to that. The story renders Lint over the real store, the way the editor does, and the input reads as connected. The 2023 expectations come back. The disconnected case is now its own story.

## Bugs found and what remains

Role/name queries and realistic API responses exposed product problems as well as test problems. Early finds included storage badge HTML ([#24031](https://github.com/galaxyproject/galaxy/issues/24031)), tooltip names ([#24035](https://github.com/galaxyproject/galaxy/issues/24035)), unnamed collapse controls ([#24036](https://github.com/galaxyproject/galaxy/issues/24036)) and unnamed dialogs ([#24037](https://github.com/galaxyproject/galaxy/issues/24037)). Repairs landed in [#24046](https://github.com/galaxyproject/galaxy/pull/24046) and [#24285](https://github.com/galaxyproject/galaxy/pull/24285).

After the last rebase, 124 stories failed an accessibility check and 7 logged a warning. Many shared a cause: buttons nested inside clickable cards and history items, unlabelled fields, small icon buttons, low contrast. 🌿[fix_client_a11y_warnings](https://github.com/jmchilton/galaxy/tree/fix_client_a11y_warnings) fixes them in the components. Product fixes stay out of the test migration's own commits.

Still open: the UserDeletion error code above, and the contrast of green, yellow and orange buttons, which is a theme decision.

## Visual checks could protect future migrations

The story catalog also opens up [visual regression testing](https://storybook.js.org/docs/writing-tests/visual-testing) as a future option. For migrations such as replacing BootstrapVue components, we could capture the same states before and after a change and review screenshot differences for spacing, wrapping, clipping or overlay regressions that behavioral tests might miss. Chromatic or local Vitest screenshot comparisons could build on these stories; adding capture, baselines and a review workflow would be separate follow-up work beyond this branch.

## Accessibility checks alongside the plays

The same states used for interaction tests can expose inaccessible controls. A missing label becomes a problem both for the test that needs to find a button and for the person who needs to use it. Storybook makes those findings inspectable, with violation highlighting and vision simulations alongside the rendered component.

The combined prototype checks rendered content, including body-level teleports, against automated accessibility rules including WCAG 2.2 AA. Desktop, narrow-panel and mobile presets also make it easier to inspect the UI at different sizes. These are useful checks, not a claim of complete accessibility or a screenshot matrix.

Every story is held to these checks. Earlier versions of this branch excused 121 stories; the fixes made those exceptions unnecessary, so they are gone. A story can still be marked `todo` while a fix is pending, but that hides every violation in it from CI, so the README asks for the rule to be named and the marker removed with the fix.

## Costs

### Runtime

All 592 stories take three to four minutes on a 4-core Linux machine, accessibility checks included. An earlier comparison, with a smaller catalog and no accessibility checks, took about 8 seconds longer than the unit tests it replaced (12%).

### Other costs

- **Longer CI.** The client unit job also installs Chromium and runs `pnpm test:browser`.
- **More tooling to maintain.** Storybook, its testing and accessibility addons, API mocking and Playwright become part of the client development setup.
- **Review size.** The catalog now spans 100 story files. Each commit holds one component's stories, plays and remaining unit tests, so a reviewer can take a smaller slice. The infrastructure is its own branch, 🌿[vitest_story_foundation](https://github.com/jmchilton/galaxy/tree/vitest_story_foundation).

<details>
<summary>Branch layers and validation — December 27</summary>

Each branch builds on the one above it:

| Branch | Commits | What it holds |
| --- | ---: | --- |
| #25547 | 1 | Row spacing for checkboxes, switches and radios |
| `fix_client_a11y_warnings` | 21 | Accessibility and warning fixes in the client |
| `vitest_story_foundation` | 14 | Storybook, browser CI, guidance and first examples |
| #24038 | 388 | Readability |
| `vitest_story_play` | 99 | Stories and plays |

| Check | Result |
| --- | --- |
| Stories in Chromium, strict accessibility | 592 of 592 pass, no exceptions |
| Unit tests | 7,620 pass, 1 skipped |
| Type-check, lint, formatting | Pass |

These counts are cases, not coverage. Several old unit tests can become one play, and a story without a play only checks that the state renders cleanly.

</details>

<details>
<summary>How conversions preserve the checks</summary>

Each component test goes through two passes, kept as one commit.

- **Story pass.** Setup moves into a `.stories.ts` file beside the component. Each story is a state worth looking at, named for that state, and API requests are answered by typed MSW handlers. The test still runs in happy-dom, but it now mounts those composed stories, so the states a developer browses and the states the test checks are the same objects.
- **Play pass.** Every check whose result a user can see moves into a play function on a story. It queries by role and label, in real Chromium. Checks about spies, request payloads or timing stay in vitest.

The conversion process calls for deliberate-break checks: the play must fail at the step it claims. Claims of stronger coverage need an old-green/new-red comparison, and independent review checks that original assertions still have a home. These are verification requirements, not a guarantee that every rendered story has an interaction check.

</details>

## How to test the changes?

- [x] Instructions for manual testing are as follows:
  1. Follow the steps in "Try it yourself" above.
- [x] I've included appropriate automated tests. `pnpm test` runs the unit tests, and `pnpm test:browser` runs the stories.

## License

- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
