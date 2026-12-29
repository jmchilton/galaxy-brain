---
upstream_base_branch: dev
pr: 24300
---
# vitest_story_play

- [PR #24300](https://github.com/galaxyproject/galaxy/pull/24300)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/vitest_story_play)

Renamed from `storybook_interactions` on 2026-10-09; the worktree directory keeps the old name.

## Status

Status: `ci_wait` (2026-12-29) — rebased onto [`vitest_readability`](../vitest_readability/index.md) `462d199a56d`; head `376ba33437c` pushed.

Draft [#24300](https://github.com/galaxyproject/galaxy/pull/24300) targets `dev`, including the foundation and readability layers.

CI: client jobs pass; CodeQL's `Math.random()` alert is code already in dev; Python jobs still running.

Worktree: `~/projects/worktrees/galaxy/branch/vitest_story_play`. Pushed to `jmchilton/vitest_story_play`. Parent: `vitest_readability`.

## Rebased onto dev — 2026-12-29

#25547 and #25554 merged, so their commits left this diff. All 99 commits kept, with authors, dates and messages. Previous head `7220360fe83` is at `refs/archive/restack-20261229/vitest_story_play`.

- **Conflicts:** five specs: the paired list creator, FormSelect, PageRevisionView, UploadFileRow and ToolCard. Dev's new tests are ported onto the stories.
- **Dev fixed two noted bugs:** the pair's unlink icon and the upload row's copy icon now work, so their `BUGS_FOUND` comments are gone. New story `Swaps Then Unpairs Pair` clicks both of the pair's buttons.
- **Job ID moved:** dev shows it in the job details table, no longer in the header, so `ToolSuccess` stories look for it there.
- **Order-dependent failure:** `ToolForm`'s stories leave a recent tool in the browser's storage, which made `PageView › Published` request an unmocked tool when it ran after them. PageView now clears recent tools first. Browser storage is still shared between story files.
- **CodeQL:** the incomplete-escaping alert in `WorkflowInvocationShare.stories.ts` is fixed. The one for `Math.random()` in `Workflow/testUtils.ts` is code already in dev.
- **Checks:** type-check (client and `packages/ui`), lint, prettier, and the specs and stories touched here. In CI: 593 of 593 stories, 7,684 unit tests.

## Rebased onto the accessibility fixes — 2026-12-27

John (2026-12-27) asked for the failures below to be fixed where they belong. The client's own causes are in [`fix_client_a11y_warnings`](../../merged/fix_client_a11y_warnings/index.md); this lane fixed what is wrong in its stories. All 99 commits kept, with authors, dates and messages. Previous head `fb876b0966c` is at the local ref `refs/archive/restack-20261227/vitest_story_play`.

- **Fixed here:** the FormText and FormUpload stories show the label their form supplies; plays follow the new names and markup.
- **Exceptions gone:** all 119 `a11y: todo` markers and `.storybook/A11Y_AUDIT.md`. Checked that the audit still bites: with the old chart wrapper put back, four BarChart stories fail.
- **New story:** UploadFileRow `Shows Composite Parts`.
- **Moved:** `WorkflowInvocationStepsPolling.test.ts` is now `WorkflowInvocationStepsInteraction.test.ts`. The GTable spec moved from `packages/ui` to `src/components/Common`, beside its stories, because the package's own type-check in CI can't see the app's stories.
- **Checks:** 592 of 592 stories pass; 818 unit files (7,620 passed, 1 skipped); type-check (client and `packages/ui`), lint and prettier.
- **Watch:** CommandPalette `Searches Scope With No Results` and `Searches Scope From Scratch` ran past their 3-second wait once, while other jobs loaded the machine. They passed in the other full runs and in four repeats.

## Rebased onto the refreshed stack — 2026-12-27

John (2026-12-26) asked for this lane to follow the refreshed foundation and readability lanes. All 99 commits kept, with authors, dates and messages. Previous head `f43eeb9477f` is at the local ref `refs/archive/restack-20261226/vitest_story_play`.

- **Conflicts:** 42 files (41 specs and the Storybook README). Four Opus agents rebuilt the specs. A script compared dev's newer test names with the result: 12 differed, five of them renamed and seven now stories. It did not compare every assertion.
- **Followed dev and the foundation:** `modelValue`/`update:modelValue`, new toast and alert markup, the read-only `toolsById`, `StoryContext`, and `mountStory`'s `stubs`.
- **Checks:** type-check, lint and prettier pass. The full unit run on the assembled lane had 7,563 passed, 1 skipped and 3 failed. The two specs behind those failures were then fixed and pass (15 tests); the full suite was not rerun. Individual commits were not tested one by one.
- **Stories:** 460 of 591 pass, 124 fail on accessibility and 7 on console warnings. The shared setup now fails a story on any console warning.

## Combined stories + play lane — 2026-11-02

John chose (2026-11-02) to collapse `vitest_stories` into this lane. Each component's stories commit and play commit fold into one "Move X tests onto stories and play functions" commit (95), plus 6 stories-only commits; infra, GDropdownItem and HistoryExportWizard moved to the foundation. Fold verified tree-identical to `a2acdefc35b` on the old base; shared play helpers (`multiselect`, `text`, `toasts`) moved into their first users. Then rebased onto restacked readability: 99 commits, 15 conflicts, 4 gate fixes ([notes](rebase_resolutions_2026-11-02.md)). Gates: type-check, unit 672 files / 5,802 passed / 1 skipped, browser 128 failed of 585 with none new vs the old tip's 152 (23 fixed). Previous heads archived under `refs/archive/restack-20261102/`.

Needs John's sign-off: dev's mocked WorkflowInvocationSteps graph-error test dropped in favor of the MSW story covering the real store path; one of dev's two byte-identical DatasetAttributes "shows why saving failed" tests dropped; new plays `SelectsRdmRecordNotRepositoryRoot` and `ChecksEachConfiguredDependency`; new `WorkflowInvocationStepsPolling.test.ts`. Watch ListCollectionCreator `Drops Deleted Dataset` (flaked once; dev changed `useCollectionCreator`).

- [Plan: Storybook Vitest addon](../../../../../projects/just_jesting_around/plan_vitest_addon.md)
- [Pipeline branches](../../../../../projects/just_jesting_around/PIPELINE_BRANCHES.md)

## Consolidated play and accessibility — 2026-10-20

Published head `3eaa09792d688138b2107ee436f99431f96de0d3`; parent `fd5fd27f67aaa9d974b2d3cbc693ef8fa0a31864`.
Four infrastructure/helper commits precede 96 per-test commits. The 26 annotated
stories are folded into their owning tests; original test messages and trailers
are retained. The exact final source tree is unchanged from the former accessibility
tip `b6d4c40d6c42af7eb469bc7b920e69433eddee9c`. The separate accessibility branch tracking was dropped at John’s request;
its [historical notes](../../abandoned/vitest_story_a11y/index.md) are archived. Maintain only this lane. Independent `fix_story_a11y_followups` is unaffected.

[Current implementation](implementation_debrief.md),
[consolidation review](../../../../../projects/just_jesting_around/reviews/combine_play_a11y_2026-10-20/review_debrief.md),
and [commit mapping](../../../../../projects/just_jesting_around/reviews/combine_play_a11y_2026-10-20/commit_mapping.json).

## Done

2026-10-09: the browser-project infra moved down into `vitest_stories`' infra commit, so this lane holds only play commits, one per test (progress in [PLAY_LOG](../../../../../projects/just_jesting_around/PLAY_LOG.md)). Tip `47cb8ba80ae` (HistoryExportWizard, 12 of 14 cases as plays): browser 34/34. [Infra review](../vitest_stories/infra_review.md).

Infra (originally `b4b0c93a433` here, now in `vitest_stories`): Storybook's Vitest addon plus browser mode.

- `vitest.config.mts` has `test.projects`: `unit`, which is the existing happy-dom config unchanged (`extends: true`), and `./vitest.storybook.config.mts`.
- `vitest.storybook.config.mts` builds on `vite.config.mjs` instead of the unit config: none of the unit config's test-only aliases or mocks apply in the browser. It adds `storybookTest()`, `@vitest/browser-playwright` with headless Chromium (the separate `vitest.setup.ts` was removed in the polish).
- `.storybook/viteConfig.ts` `adaptViteConfig()` is the old `viteFinal` body, shared by Storybook and the browser project.
- Scripts: `test`, `test:watch`, `test:ui` and `test:coverage` are pinned to `--project unit`, so CI (`client-unit.yaml` runs `pnpm test`) and the Makefile are unchanged. `test:browser` runs `--project storybook`.
- `addons` includes `@storybook/addon-vitest`, which adds the test panel in the Storybook UI.
- First play function: HistoryExportWizard `ExportsDirectDownload`, using `fn()` for `onOnExport`, role queries and `userEvent`. It went red for the right reason first (wrong destination), then green.
- Results:
  - Browser project: 27/27 (26 render smoke tests plus 1 play).
  - Full unit project: 564 files, 4335 tests pass.
  - `vue-tsc` is clean, and `build-storybook` works.

## Gotchas

- Before the first run, do `pnpm exec playwright install chromium`; the browser version is pinned to the node `playwright` 1.64.
- `resolve.tsconfigPaths: true` in `vite.config.mjs` makes vite follow tsconfig `paths`. The prototype mapped `msw-storybook-addon/csf3` to its `.d.mts`, so vite pre-bundled the declaration file as an empty module ("does not provide an export named 'mswLoader'"). It's replaced by the `types/msw-storybook-addon.d.ts` shim. Any `paths` entry has to point at code, not declarations; the Storybook ones use extensionless `dist/index`, which resolves to `.js`.
- Event listener args are `on` plus the event name, so `onExport` becomes the `onOnExport` arg.
- The browser run warns `Invalid input options ... "define"` (rolldown optimizer); it's harmless, and the cause isn't chased.
- Config loading prints native-config warnings; set `VITE_CONFIG_NATIVE_IGNORE_WARNING=true`.

## Rebased onto the clean stack — 2026-10-13

Rebased the 68 play commits onto the new `vitest_stories`, which now sits on readability, `fix_story_a11y` and latest dev. A11y checks were moved into plays or kept beside them. 27 plays in 9 files broke on a11y's markup and were repaired in their owning commits. Dropped the FormNumberList plays commit. 67 commits. Type-check passes; unit 582 files; browser 67 files / 419 tests. Pushed `b9d034bf9f1` with lease on `8f8725d5bf4`, then `c4941bce373` on stories `1d8c99cd058`. [Cascade record](../vitest_readability/subagents/rebase_cascade_2026-10-13.md).

## Next

- Plan steps 2–5: port 3–4 FormData cases to play functions, compare wall time, decide on compat console errors, and take Interactions-panel screenshots.
- Add a CI job for `test:browser` (open question: blocking or not).

## Restacked onto published stories — 2026-10-16

Published `fd94d33f27719db097932206e99f32d302a3a5a9` on `jmchilton/vitest_story_play`, based on stories `4e60254eded0e18ae7737161fec2ce42c16c770f`. Replayed only the 99 commits above actual old stories cut `f2a726da91a19e070a60d6d42cfa6f946ea06a47`, preserving all messages and trailers. Original play head `5673676726e0ae2430cb0d73f28cf61b60eaae0b` remains at `backup/vitest_story_play-before-clean-restack-20261016`. Exact old-head lease used; remote verified.

Kept play changes by default and retained current dev/story assertions. Adapted current controls, popovers and live job UI without weakening checks. [Implementation and validation](implementation_debrief.md), [normal review and scoped challenge](subagents/rebase_2026-10-16.md), [conflict resolutions](rebase_resolutions_2026-10-16.md), and [commit mapping and dependency audit](../../../../../projects/just_jesting_around/readability_assessment/story_restack_2026-10-16.json). Prototype and no-PR status remain. The separate a11y and real-API branches were audited but not rebased in this core restack.

## Dependent rebase — 2026-10-20

Published `735da91611e343c370e5150d619691ad4407b112` onto parent `fd5fd27f67aaa9d974b2d3cbc693ef8fa0a31864`. All 99 own-layer messages/trailers preserved, exact original remote-head lease and resulting remote SHA verified. Published prototype; no upstream PR intent. [Current validation and decisions](implementation_debrief.md); [scoped challenge](test_challenges_debrief.md).

## RFC publication — 2026-10-20

John explicitly requested opening this branch with title `[RFC][WIP] Adopt Storybook for richer, easier review of client unit tests`, superseding the prior reference-only/do-not-PR instruction. Opened as a draft for discussion, not merge readiness. Preserve draft status until John asks otherwise; known accessibility failures and missing browser CI remain. Published source unchanged; no rebase or new test run. [Description](pr_description.md).


## History organization — 2026-10-20

Published `23418c7619409a91dccb5f01ac65433840d26f2e` with the exact preceding-head lease. One shared-infrastructure commit is first, followed by GDropdownItem as the example, then the remaining per-test conversions. 96 own-layer commits; final source tree is identical to the preceding head.

All existing branches remain complete. No smaller review branches or PRs were created. The agreed future extraction is small domain batches (roughly 5–10 tests), when John requests it. Original heads remain in local recovery refs under `refs/archive/test-history-20261020/`. [History reorganization and verification](../../../../../projects/just_jesting_around/history_reorganization/README.md). No source changes or new test runs; existing review/CI/accessibility holds remain.


## Helpers with their consumers — 2026-10-20

Published `a2acdefc35ba703778e9279022f87ca98df8faf8` using the exact preceding-head lease. The opening commit contains five framework/configuration files. Its three play-helper paths now arrive with their consuming plays; completed accessibility audit evidence and its README link arrive with the final conversion.

All five final source trees remain identical to their preceding heads. The full experiment remains on the existing branches; no domain branches or new PRs were created. [Helper colocation, verification and current commit links](../../../../../projects/just_jesting_around/history_reorganization/consumer_colocation_2026-10-20/README.md). Existing draft, CI and full-catalog accessibility holds remain.
