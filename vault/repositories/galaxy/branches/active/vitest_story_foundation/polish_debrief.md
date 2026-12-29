# Polish debrief: vitest_story_foundation

- **CI:** fork CI on `8d3fbd1c46a` is queued. The last green client run was on `d68a978b5dd`, before hardening, so a green Client Unit Testing run on this head is still needed before a PR opens.
- **[Checklist](pr_checklist.md):** six of six pass. It first failed on the lockfile: regenerating it had dropped the `libc` hints of 45 existing packages and added a second `@vitest/utils`. Both are repaired. Several comments were corrected, and an unmocked API request is now logged even when the play fails first.
- **[Description](pr_description.md):** strengthened once. It now defines a story, says what coverage was dropped, and answers flakiness, cost and overlap with Selenium. The #24300 figures were checked against its CI logs.
- **Flakiness:** `pnpm test:browser` passed ten times out of ten on this head, while other test runs were using the machine.
- **Galaxy checks** after the checklist fixes: type-check, prettier, 10 browser tests and 174 related unit tests pass, and a frozen install accepts the lockfile. Only a docs paragraph was rewrapped since. The full unit suite (820 files, 7,225 passed) last ran at `e9c5f04b325`. No Python changes, so no mypy or `make format`.
- [Titles](pr_titles.md) and [tags](pr_tags.md) are ready.

Before publishing: `screenshots/` is gitignored, so the image needs uploading. The parent, [`stacked_checkbox_target_size`](../../merged/stacked_checkbox_target_size/index.md), has to merge first.

Left for John, none blocking:

- Attach a built Storybook to each pull request, as a follow-up? Reviewers have to check out a branch to see its stories.
- #24300's browser step is red: 126 of 585 stories fail, nearly all on accessibility. Refresh it before this description links to it?
- Add a story for checkbox and radio groups?

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/vitest_story_foundation/differential-review/snapshots/20261227T005619Z-polishing-8d3fbd1c46a7.json
  polishing @ 8d3fbd1c46a7 vs stacked_checkbox_target_size (merge-base fb9c5c3aa8f1)
  since 20261227T002130Z-hardening-841f20bf9e01:
    commits: 0 same, 11 rebased, 3 changed, 0 new, 0 dropped
    hunks:   217 carried, 13 changed, 11 new, 8 dropped
    changed 187f425bf4a4 Add Storybook with Vitest browser plays and accessibility checks (22 differing hunks)
    changed d4b855180379 Move HistoryExportWizard tests onto stories and play functions (1 differing hunk)
    changed 8d3fbd1c46a7 Run Storybook browser tests in client CI (1 differing hunk)
```
