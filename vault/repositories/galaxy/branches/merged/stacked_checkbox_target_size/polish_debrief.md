# Polish debrief: stacked_checkbox_target_size

- **CI:** fork CI on `fb9c5c3aa8f` is queued, so there are no results yet. The change is CSS and two template classes.
- **[Checklist](pr_checklist.md):** nine of nine pass. Two suggestions applied: a comment moved next to the line it explains, and the commit message no longer says every stack is fixed.
- **[Description](pr_description.md):** strengthened once. It now says up front that it moves away from the row height kept in #24090 and #24123, and that the drilldown arrows still fail.
- **Galaxy checks:** prettier, eslint, type-check and 521 related unit tests pass on `87b7e3e9448`; after the comment move, prettier and the 39 `GRadio` tests. No Python changes, so no mypy or `make format`.
- [Titles](pr_titles.md) and [tags](pr_tags.md) are ready.

Before publishing: `screenshots/` is gitignored, so the four images need uploading.

Left for John, none blocking: a `release_26.2` backport for tool form radios, a story for the groups on `vitest_story_foundation`, and a separate fix for the drilldown arrow.

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/merged/stacked_checkbox_target_size/differential-review/snapshots/20261227T002816Z-polishing-fb9c5c3aa8f1.json
  polishing @ fb9c5c3aa8f1 vs origin/dev (merge-base 7a37cb6d63d3)
  since 20261227T001756Z-hardening-87b7e3e94485:
    commits: 0 same, 0 rebased, 1 changed, 0 new, 0 dropped
    hunks:   4 carried, 1 changed, 0 new, 0 dropped
    changed fb9c5c3aa8f1 Keep stacked checkboxes, switches and radios 24px apart (1 differing hunk)
```
