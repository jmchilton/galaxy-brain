Run via claude-opus-5-6 at high effort.

# Test challenges debrief: vitest_story_foundation

Started from `d68a978b5dd` (dev `7a37cb6d63d`). Six fixup commits, not squashed or pushed.

## What changed

| Fixup | Belongs to | Change |
| --- | --- | --- |
| `5bc37bfb4ec` | Document readable client test patterns | Two README claims corrected (below). |
| `0c3f74b8686` | Improve readability of Register tests | Test now covers `disableLocalAccounts` and `oidcIdps`, the two form props it left out (dev did too). |
| `130e4a50dec` | Add file source test factory | RDMDestinationSelector passes only `id`, `uri_root` and `type`; it had been repeating every factory default. |
| `614788bd5a2` | Add Storybook with Vitest browser plays | Stories fail on console warnings and errors. Client README documents stories, plays and `pnpm test:browser`. |
| `d965ce7dbfa` | Move GDropdownItem tests onto stories | The play asserts the click reached the item's listener, not only that the menu closed. |
| `8508384584c` | Move HistoryExportWizard tests onto stories | See below. |

### Browser project hid Vue warnings

Before, a story with a Vue warning passed: it was printed among roughly 75 KB of expected compat deprecations. Dev's unit setup fails on the same warning. Now:

- `client/.storybook/console.ts` records `console.warn` and `console.error` during a story and `preview.ts` fails the story afterwards. A play that expects a message spies on that console method and asserts it; no extra opt-out was needed.
- The list of expected compat deprecations moved from `tests/vitest/setup.ts` to `tests/vitest/vueWarnings.ts`, so both projects use one definition. The unit rules did not change.
- Expected deprecations logged during a story are no longer printed. The few logged while modules load still are.

Mount options that Vue Test Utils ignores don't exist in the browser project. Unit tests that mount stories go through the same adapter as other unit tests, so they keep dev's check.

### HistoryExportWizard

- Dropped the "should display format options" unit test, which read `data-export-format` attributes. The new `ExportsChosenFormat` play picks Compressed TGZ and checks that `tar.gz` is exported. Selenium's `test_history_export.py` also selects both formats by that attribute.
- Dropped the static stories `WithRemoteFileSource`, `WithZenodo` and `WithUserAndDefaultZenodo`. All rendered the same first step as `DownloadOnly`, and the plays use the same plugin setups. No descendant refers to them outside this file.
- `SuggestsRemoteFileName` finds the field by its label and also checks that Export stays disabled until the file is named.
- The `a11y: todo` exceptions were stale. Dev has fixed `button-name`, `label-title-only` and `link-in-text-block` here. The two Zenodo plays are now strict. Plays ending on the export step keep `todo` for a different rule, `target-size` on the include-options switches, which the old comments did not mention.
- Fixtures state only the fields that matter, and the unit test no longer passes a router that the helper already supplies.

### README corrections

- It said resetting a shared mock such as `sanitizeHtml` does not restore its implementation. In Vitest 4.1.11 `mockReset()` does and `mockClear()` does not; I checked both.
- It said a `useConfig` mock returning a plain object reads as undefined in templates. That is true of `{ value: {...} }`, not of a bare object, which breaks `config.value` in scripts instead. This one is from Vue's unwrapping rules, not a test run.

## Challenged and kept

- **parseBool, UserBeaconSettings**: same cases as dev, clearer. UserBeaconSettings' button lookup by text is better than dev's colour classes.
- **Register**: only checks that config reaches props, but it is one small test, and a missing prop there would change who can register.
- **GDropdownItem unit tests**: navigation cancellation, emitted events and checkbox roles. A user can't see the first directly, and the role cases are cheap as a table. They don't repeat the play.
- **GDropdownItem play**: overlaps "close the menu when an action item is clicked" in dev's `GDropdown.test.ts`. Kept as the small example, and it runs in a real browser with real positioning. I left dev's test alone.
- **sanitizeHtml profile unit test**: tests implementation, but the profile is invisible to users and dev added the test on purpose.
- **Unused `useStoryMount` options** (`global`, `pinia`, `attachTo`, `instrumentLocalization`) and `StoryOf`: little or no use in this branch, but descendants call them. Scope evaluation may want to look.
- **No E2E test**: the branch changes no product behaviour, the browser project is itself the higher layer, and Selenium already covers both history export formats end to end.
- **No test file for the Storybook guards**: checked with a throwaway story instead, below.

## Coverage compared with dev

- **GDropdownItem**: all nine dev cases are present, plus the play.
- **HistoryExportWizard**: every dev behaviour is covered: both formats, download/remote/Zenodo destinations, user Zenodo preferred over the default, directory input, Zenodo setup, name placeholder and required state, the export event, and the sanitizer profile. Many dev assertions sat behind `if (x.exists())` and could be skipped silently; the plays can't be. The only one dropped is the `g-form-input` class check, an implementation detail.
- **Register**: dev also set `allow_local_account_creation`, `show_welcome_with_login` and `welcome_url`, which the component doesn't read.

## Can the assertions fail?

Each break was temporary and reverted.

- Wizard: preferring the default Zenodo, allowing an unnamed export, ignoring the chosen format, and renaming the download option failed `PrefersUserZenodo`, `SuggestsRemoteFileName`, `ExportsChosenFormat` and `ExportsDirectDownload` respectively.
- GDropdownItem: not emitting `click` failed the play at the new assertion. Breaking cancellation and the checkbox role failed the matching unit tests.
- Dropping a Register prop and the `links` profile failed their unit tests.
- Throwaway story: a Vue prop warning, `console.error`, an error thrown in a click handler, an unmocked API request and an axe violation each failed their own story. A spied-on `console.error` passed, and so did the story after it.
- The unit project still fails on a Vue prop warning and on a Galaxy component relying on Vue 2 data merging.
- Not shown: a Vue Router warning failing a story. My probe didn't trigger one. Router warnings use `console.warn`, which is watched.

## Checks

- Full unit suite, run because the shared setup file changed: 820 files, 7,224 passed, 1 skipped, 1 failed. The failure was a 5-second timeout in `WorkflowList.test.ts` ("scrolls the card list back to the top") on the loaded machine; the file passed when rerun alone (18 tests).
- Browser project: 2 files, 10 tests passed (12 before: three static stories dropped, one play added).
- Affected unit files plus `tests/vitest`: 11 files, 64 tests passed.
- Type-check passed. Prettier clean on touched files; eslint clean on those under `src` (it doesn't cover `.storybook` or `tests`).
- Not run: `build-storybook`, the Storybook UI, and each commit on its own after squashing.

## For the rebase and later steps

- **Shared helpers**: no name or signature changed in `stories.ts`, `__mocks__/*` or `fileSources.ts`. New: `tests/vitest/vueWarnings.ts` (`isEnabledCompatDeprecation`, `logVueWarning`) and `.storybook/console.ts` (`watchConsole`, `failOnConsoleMessages`).
- **Behaviour change for descendants**: their stories will now fail on console warnings and errors. I did not run them, so the number affected is unknown. Their `a11y: todo` comments are probably stale too, since dev has since fixed audited issues.
- **Commit messages to update when squashing**: the HistoryExportWizard message says the format id-to-label check stays in vitest, which is no longer true. The Storybook message could add console warnings to what fails a story.
- **Limits**: only `/api/` requests are checked for handlers. The wizard stories load RO-Crate and Zenodo logos from external sites; no assertion needs the image to load.

## Open questions for John

1. Should every story fail on console warnings and errors from the start, as I've made it? It matches the unit tests, but the descendant lanes will have to fix whatever it finds.
2. The include-options switches are smaller than WCAG 2.2's minimum target size (32 by 18 px, 24 by 24 needed). Fix the switch in a separate branch? Three wizard plays keep an exception until then.
