# Implementation debrief: vitest_story_foundation

STATUS: READY. 14 commits, head `8d3fbd1c46a`, on [`stacked_checkbox_target_size`](../../merged/stacked_checkbox_target_size/index.md) `fb9c5c3aa8f`, itself on dev `7a37cb6d63d`.

## What hardening changed

- **Stories are stricter:** console warnings and errors, requests from loaders and leftovers from an earlier story now count. Design tokens load, so axe sees real colours and sizes.
- **One Vite config** for Storybook and the browser tests, which had differed.
- **Smaller helpers:** `mountStory` relies on Storybook and the `mount()` adapter; `configurationHandler` replaces `expectConfigurationRequest`.
- **No accessibility exceptions:** the parent branch fixes the switch spacing the wizard stories tripped over.
- **Developer docs** list stories next to the other test types.
- **History:** three commits change existing test code before Storybook arrives.

## Steps

| Step | Result |
| --- | --- |
| [Test challenges](test_challenges_debrief.md) | Six fixups |
| E2E polish, performance | Not applicable |
| [Codex review](codex_review.md) | 23 findings, 14 acted on |
| [Strict maintainability review](thermo_nuclear_review.md) | Five findings, all acted on; interface changes for the lanes listed there |
| [Refactor baseline](baseline_refactor.md) | Three refactor commits ahead of Storybook |
| [Scope evaluation](scope_evaluation.md) | Space the switches and mention stories in the docs; John moved the first to its own branch, both are done |
| Screenshots | Not relevant: no product UI changes in this branch |

Checks at `841f20bf9e0`: type-check passes, browser project 2 files and 10 tests, affected unit tests 11 files and 65 tests. The full unit suite (820 files, 7,225 passed) last ran at `e9c5f04b325`, before the history rewrite and the rebase onto the parent.

## Open questions for John

- Should console warnings fail every story from the start? Kept, as in the unit tests.
- Add a short story for checkbox and radio groups, so radios, wrapped groups and the small size are covered too? Not added.

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/vitest_story_foundation/differential-review/snapshots/20261227T002130Z-hardening-841f20bf9e01.json
  hardening @ 841f20bf9e01 vs jmchilton/stacked_checkbox_target_size (merge-base 87b7e3e94485)
  since 20261226T211718Z-implementation-d68a978b5dd8:
    commits: 0 same, 4 rebased, 6 changed, 4 new, 1 dropped
    hunks:   207 carried, 12 changed, 19 new, 5 dropped
    changed 6881876e3d32 Document readable client test patterns (2 differing hunks)
    changed b60f7c614816 Improve readability of Register tests (1 differing hunk)
    changed 777ed0c63002 Add file source test factory for RDMDestinationSelector tests (1 differing hunk)
    new     d2aeee810710 Move Vue warning rules and the test router out of the vitest setup
    new     ae79ba05cdf8 Split the typed API mock handlers from the node mock server
    new     a4e7009fd85c Mock the configuration request with configurationHandler in unit tests
    changed 330111ab197c Add Storybook with Vitest browser plays and accessibility checks (17 differing hunks)
    changed 07713f7fd097 Move GDropdownItem tests onto stories with a menu-closing play (2 differing hunks)
    changed 03624adecc6a Move HistoryExportWizard tests onto stories and play functions (2 differing hunks)
    new     841f20bf9e01 Run Storybook browser tests in client CI
```
