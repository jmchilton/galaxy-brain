Run via claude-opus-5-6 at high effort.

The parts of the shared unit test support that Storybook needs, but that could not be used outside a vitest worker, now move into modules of their own in three refactor commits before Storybook arrives.

The final tree is identical to the previous head, `05df4ab8e51`, which is saved locally at `refs/archive/harden-20261226/before-baseline`. Nothing is pushed.

## What moved ahead of Storybook

| Commit | Change |
| --- | --- |
| `13de183ccd0` | The expected compat deprecations and Vue warning handler move from `setup.ts` to `vueWarnings.ts`, and `createTestRouter` from `helpers.js` to `router.ts`. Neither new file imports vitest. `helpers.js` still exports the router. |
| `885c6929afa` | The typed `http` handlers and the answer to an unmatched request move from `__mocks__/index.ts` to `__mocks__/http.ts`, which doesn't import `msw/node` or vitest. |
| `7b5f23db487` | `configurationHandler` replaces `expectConfigurationRequest`. This was the branch's last commit; it now also adds the handler it uses. |

Apart from the lockfile, the Storybook commit now removes or replaces 17 lines of existing files, down from 123. It no longer touches `setup.ts` or `helpers.js`.

## Kept in the Storybook commit

- **`useServerMock()` counting its callers**: no test needs it until `useStoryMount()` calls it too.
- **`appHandlers`**: only stories use these defaults.
- **`package.json`, `tsconfig.json`, `vitest.config.mts` and ignore files**: they name Storybook packages, files or projects.

## README and comments

- The general test guidance stays in the first commit, and the story section arrives with Storybook.
- The sentence naming the GDropdownItem files as an example moved to the commit that adds them, and the statements that CI runs the stories moved to the CI commit.
- Comments in the refactor commits don't mention Storybook. The Storybook commit restores their final wording.

## Resulting commits

The first seven are unchanged and keep their SHAs.

1. `80e4c234de2` Document readable client test patterns: general guidance in the client README.
2. `ac8dc3c3903` Improve readability of parseBool tests.
3. `0f4e6b2169f` Improve readability of UserBeaconSettings tests.
4. `fc1ff400095` Improve readability of Register tests.
5. `d9da16dc91d` Add file source test factory for RDMDestinationSelector tests.
6. `69f07163f22` Use the file source test factory in HistoryExportWizard tests.
7. `1f2a9b3ade2` Use typed native mounting for dropdown navigation tests.
8. `13de183ccd0` Move Vue warning rules and the test router out of the vitest setup: refactor, new.
9. `885c6929afa` Split the typed API mock handlers from the node mock server: refactor, new.
10. `7b5f23db487` Mock the configuration request with configurationHandler in unit tests: refactor, moved from the end.
11. `6c5dd2d0de0` Add Storybook with Vitest browser plays and accessibility checks: infrastructure and docs, less what moved.
12. `f722ee364fc` Move GDropdownItem tests onto stories with a menu-closing play: also gains the README example sentence.
13. `59cf5aae74b` Move HistoryExportWizard tests onto stories and play functions: same change, new SHA.
14. `ad0f8d216dd` Run Storybook browser tests in client CI: also gains the README's CI statements.

## Checks per commit

Each commit was checked out on its own. Unit runs were samples chosen for the change, not the full suite.

| Commit | Type-check | Unit tests | Browser |
| --- | --- | --- | --- |
| `13de183ccd0` | pass | 55 files, 647 passed, 1 skipped: `tests/vitest` and every file using the test router | no stories yet |
| `885c6929afa` | pass | 56 files, 508 passed: `src/api` and one in five of the files using the mock server | no stories yet |
| `7b5f23db487` | pass | 63 files, 393 passed: both changed tests and their directories, `tests/vitest`, and others | no stories yet |
| `6c5dd2d0de0` | pass | 39 files, 455 passed | exits 1: "No test files found" |
| `f722ee364fc` | pass | 12 files, 235 passed | 1 file, 4 passed |
| `59cf5aae74b` | pass | 2 files, 7 passed | 2 files, 10 passed |
| `ad0f8d216dd` | pass | 24 files, 334 passed | 2 files, 10 passed |

- `pnpm test:browser` can't pass at the Storybook commit, which has no stories. The next commit is the first to exercise that setup in a browser. CI starts running it only in the last commit.
- Prettier passes on the touched files under `client/` in all seven, except the ones it does not format: the lockfile, the generated `mockServiceWorker.js` and `.prettierignore`.
- Commits 1 to 7 were not rechecked, as they are unchanged.
