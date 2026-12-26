Run via claude-opus-5-6 at high effort.

**Recommendation: yes, a small scope change. Add one commit that puts a little space between the include-options switches, and drop the three wizard accessibility exceptions.** The switches don't need enlarging: they fail only because they are stacked less than 24 px apart, and spacing them passes axe with no change to the shared switch. The foundation would then ship with no `a11y: todo`. While there, name stories in `doc/source/dev/writing_tests.md` (a table row and a sentence). Everything else stays as implemented; the other expansions are follow-ups.

Evaluated `7a37cb6d63d..ad0f8d216dd`, 14 commits. Without `pnpm-lock.yaml` and `mockServiceWorker.js` it is 34 files, +1057/−795; without the two READMEs as well, 32 files, +929/−766.

## Possible Decompositions

How the branch could split into PRs. This is for John to choose from, not a recommendation. Sizes are summed from the commits, without generated files.

| # | Commits | Content | Size |
| --- | --- | --- | --- |
| 1 | `80e4c234de2` | README readability guidance | +77/−27 |
| 2–4 | `ac8dc3c3903`, `0f4e6b2169f`, `fc1ff400095` | parseBool, UserBeaconSettings and Register tests | +86/−123 |
| 5–6 | `d9da16dc91d`, `69f07163f22` | File source factory and its two uses | +36/−18 |
| 7 | `1f2a9b3ade2` | GDropdownItem typed mounting | +12/−7 |
| 8–10 | `13de183ccd0`, `885c6929afa`, `7b5f23db487` | Test support split into browser-safe modules | +143/−126 |
| 11 | `6c5dd2d0de0` | Storybook, plays, accessibility, docs | +446/−17 |
| 12 | `f722ee364fc` | GDropdownItem stories | +82/−37 |
| 13 | `59cf5aae74b` | HistoryExportWizard stories | +193/−464 |
| 14 | `ad0f8d216dd` | Browser tests in CI | +9/−3 |

**What depends on what**, from trial merges in a throwaway clone (text conflicts only; no tests were run on the reordered trees):

- 1, 2, 3, 4, 5, 7 and the group 8–10 each apply to dev alone. 6 needs 5.
- 11 needs 8–10.
- 12 conflicts without 7, and 13 without 6. 13 also imports the factory from 5.
- 14 can go before 13, with an identical final tree.
- 11 has no stories, so `pnpm test:browser` fails there. It shouldn't be a PR without 12.

| Option | PRs, in landing order | What it gives | What it costs |
| --- | --- | --- | --- |
| **A. One PR** | 1–14 | One decision; the commits already read in order | Test style and a new tool are debated together |
| **B. By theme** | (1) Readability, 1–7, +211/−175. (2) Storybook, 8–14 | An easy first PR; Storybook gets its own discussion | The second waits for, or stacks on, the first |
| **C. By theme, with the refactor apart** | (1) Readability, 1–7. (2) Test support, 8–10. (3) Storybook, 11–14, +730/−521 | 1 and 2 can be reviewed in parallel, and neither needs Storybook to be agreed | The split in 2 has little purpose without 3 |
| **D. Smallest working Storybook first** | (1) 7–12 and 14, +692/−190. (2) Wizard, 5, 6 and 13, +229/−482. (3) README and small tests, 1–4, any time | The first PR shows only the tool and a small example; the wizard becomes the first domain batch | No story in the first PR mocks an API request |
| **E. Fine-grained** | (1) 1. (2) 2–4. (3) 5–6. (4) 8–10. (5) 7, 11, 12, 14. (6) 13 | Each PR is a few minutes' reading except the fifth | Six PRs for one idea; the lanes rebase repeatedly |
| **F. CI gate last** | Any of the above, with 14 as its own final PR | The blocking step is decided separately | Stories can break unnoticed until it lands |

The recommended spacing commit can go with the wizard, or first as its own PR.

## Scopes considered

| Scope | Verdict |
| --- | --- |
| [As implemented](#as-implemented) | Sound; the base for the recommendation |
| [Space the switches here](#space-the-include-options-switches-here) | **Do in this branch** |
| [Mention stories in the developer docs](#mention-stories-in-the-developer-docs) | **Do in this branch**, minor |
| [Enlarge the shared switch](#enlarge-the-shared-switch) | Follow-up, if wanted at all |
| [Storybook only](#storybook-only) | No; a PR split covers it |
| [Readability only](#readability-only) | No; same |
| [Without HistoryExportWizard](#without-historyexportwizard) | No |
| [With the first extraction batch](#with-the-first-extraction-batch) | Follow-up: the first PR after this one |
| [Collect stories next to galaxy-ui components](#collect-stories-next-to-galaxy-ui-components) | Follow-up, with the first such story |
| [`configurationHandler` cleanup](#configurationhandler-cleanup) | Belongs here; keep |
| [File source factory in more tests](#file-source-factory-in-more-tests) | Follow-up |
| [Trim unused `useStoryMount()` options](#trim-unused-usestorymount-options) | No |
| [Console messages fail stories](#console-messages-fail-stories) | Keep; John's open question |

### As implemented

README guidance, small readability examples, Storybook with plays and accessibility checks, two components moved to stories, and a blocking CI step.

| Pros | Cons |
| --- | --- |
| <ul><li>Complete: a later batch adds only stories and tests</li><li>The two examples differ usefully: a small shared component, and a multi-step form with mocked requests</li><li>The browser CI step is cheap: 22 seconds with the Chromium install, against 7.5 minutes for the unit tests, in fork run 52002523253</li></ul> | <ul><li>Two themes in one branch</li><li>Three of the wizard's five plays are exempt from accessibility checks, in a file meant to be copied</li></ul> |

### Space the include-options switches here

Add a gap between the stacked switches in `client/src/components/Common/ExportIncludeOptions.vue`, in its own commit before the wizard stories, and remove `a11y: { test: "todo" }` from the three plays.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes a real defect the new checks found, in all three wizards that use this component</li><li>`todo` hides every violation in a story from CI, so removing it makes all the wizard plays enforced</li><li>The example that later stories copy carries no exception</li><li>A few lines of CSS in one component</li></ul> | <ul><li>A visible product change in a branch that otherwise changes none: the list grows by about 8 to 16 px</li><li>Fixes this list only, not other closely stacked switches</li></ul> |

<details>
<summary>What I measured</summary>

I built Storybook from the current head into a temporary directory and ran axe with the preview's rule tags on `ExportsDirectDownload` and `SuggestsRemoteFileName`, after their plays. `ExportsChosenFormat` ends on the same step with the same switches; I did not measure it.

- As is: `target-size` on all three switches. Each is 32 by 18 px, and they are 20.4 px apart. axe accepts a smaller target if there is 24 px of clear space around its centre, the spacing exception in WCAG 2.2.
- With a 0.25rem gap they are 24.4 px apart and the violation is gone. With 0.5rem it is gone too, with more room if the font changes.
- Setting a 24 px minimum height on the label, or enlarging the switch itself, also passes.

No other rule failed, apart from `region`, which Storybook's accessibility addon turns off. This was a CSS override in the built Storybook, not a change to the component, so the real change still needs the browser tests.

The earlier debrief put this to John as "fix the switch in a separate branch?", assuming the switch had to grow. That is no longer the choice.

</details>

### Mention stories in the developer docs

Add a row for client stories to the test-type table in `doc/source/dev/writing_tests.md`, and a sentence in its client section saying CI runs them too.

| Pros | Cons |
| --- | --- |
| <ul><li>That page is where contributors choose a kind of test, and it knows only `make client-test`</li><li>The CI step is blocking, so a red run should be explained there</li></ul> | <ul><li>One more file, outside `client/`</li></ul> |

The older pages under `client/docs/unit-testing/` overlap with the README too. Merging them is a separate cleanup.

### Enlarge the shared switch

Make GCheckbox's switch, or its label, at least 24 px high in `client/packages/ui`.

| Pros | Cons |
| --- | --- |
| <ul><li>Covers every stacked switch at once</li></ul> | <ul><li>Changes the look or row height of switches in about 20 client files, and in a component the Tool Shed shares</li><li>Needs a design decision and visual checks unrelated to this branch</li><li>Not needed for the wizard to pass</li></ul> |

### Storybook only

Leave out the README guidance and the three examples that have nothing to do with stories (parseBool, UserBeaconSettings, Register).

| Pros | Cons |
| --- | --- |
| <ul><li>One theme</li><li>Merges cleanly without commits 1–4</li></ul> | <ul><li>Saves only +163/−150</li><li>The advice on when to write a unit test and when a play loses its other half</li><li>`vitest_readability` would have to carry them again</li></ul> |

Commits 5–7 stay in this scope: the stories need the factory, and the other two are the clean "before" for the story commits.

### Readability only

Commits 1–7, with Storybook left to the larger lanes.

| Pros | Cons |
| --- | --- |
| <ul><li>Easy to agree on</li></ul> | <ul><li>Gives the story lanes nothing to build on, which is the point of the branch</li></ul> |

### Without HistoryExportWizard

GDropdownItem as the only example. John has decided to include the wizard; I agree.

| Pros | Cons |
| --- | --- |
| <ul><li>Removes the largest test rewrite, +193/−464</li><li>No accessibility exceptions to discuss</li></ul> | <ul><li>GDropdownItem mocks no requests, so per-story API handlers would have no example or CI coverage</li><li>Loses the clearest case for plays: many of the old assertions were skipped silently</li></ul> |

### With the first extraction batch

Also move ObjectStoreBadges, ConfigurationMarkdown, InstanceDropdown, ObjectStoreRestrictionSpan and ToolSelectPreferredObjectStore to stories.

| Pros | Cons |
| --- | --- |
| <ul><li>Shows more of the range: hover popovers, toasts, a decorator per provider</li><li>Small components that are quick to review</li></ul> | <ul><li>About 340 lines of stories and 170 of tests, plus shared fixtures for users, toasts and object stores</li><li>Written against older code: they need the console check, the new helper options and an audit of their `todo` comments</li><li>Adds examples, not infrastructure</li></ul> |

As the next PR it tests whether a batch really can be small and independent. If John wants one more component here, ObjectStoreRestrictionSpan is the best candidate: 55 lines, no shared fixtures, no accessibility exception, and it shows how to test a tooltip rendered outside the component.

### Collect stories next to galaxy-ui components

Add `client/packages/ui/src` to Storybook's story paths. Codex raised this; the README now says stories belong in `src`.

| Pros | Cons |
| --- | --- |
| <ul><li>One line in `main.ts`</li><li>A story placed there today is ignored without a message</li></ul> | <ul><li>No such story exists here or in the lanes, which put GButton and GLink stories in `src/components/BaseComponents`</li><li>More than one line in practice: the package has its own type-check, no Storybook dependency, and its own meaning for `@/`</li><li>First needs a decision on where these stories live</li></ul> |

### `configurationHandler` cleanup

`DatasetError.test.ts` and `ToolCard.test.js` use the new handler, and `expectConfigurationRequest` is gone.

| Pros | Cons |
| --- | --- |
| <ul><li>The branch adds the new handler, so leaving the old one would leave two names for the same thing</li><li>Those were its only two callers; three changed lines in each file</li></ul> | <ul><li>Touches two tests that otherwise have nothing to do with the branch</li></ul> |

It belongs here. Many other tests write their own `/api/configuration` handler; converting those doesn't.

### File source factory in more tests

`ExportRemoteSourceSelector`, `InvocationExportWizard` and `HistoryArchiveWizard` tests spell out the same file source that the new factory returns.

| Pros | Cons |
| --- | --- |
| <ul><li>Removes three near-identical literals</li></ul> | <ul><li>Widens the diff without improving the foundation</li><li>`vitest_readability` already converts `HistoryArchiveWizard`; the other two fit there</li></ul> |

### Trim unused `useStoryMount()` options

Only `props` is used in this branch. `stubs`, `pinia`, `router`, `attachTo` and `instrumentLocalization` wait for later stories.

| Pros | Cons |
| --- | --- |
| <ul><li>Reviewers see no unused options</li></ul> | <ul><li>Saves about a dozen lines</li><li>In `vitest_story_play`, 11 test files use `router`, 10 `stubs`, 7 `pinia`, 4 `instrumentLocalization` and 2 `attachTo`, so the first batches would add them back one by one</li></ul> |

### Console messages fail stories

Already in the branch, and already a question for John. The alternative is to print the messages and not fail.

| Pros of failing | Cons of failing |
| --- | --- |
| <ul><li>Same rule as the unit tests</li><li>Both current components pass, so it costs nothing now; adding it after 100 stories exist would be a project</li></ul> | <ul><li>The lanes have to fix whatever it finds, and nobody has counted that yet</li></ul> |

From a scope point of view it belongs in the foundation.

## Remarks on earlier decisions

None of them looks wrong for scope reasons.

## Questions for John

1. Add the spacing commit here and drop the three exceptions? It replaces the open question about enlarging the switch.
2. Still open from before: should console warnings fail every story from the start? I would keep it.
