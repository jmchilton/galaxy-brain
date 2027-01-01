# Initial implementation debrief

For remote files, "Add Column from Metadata" has one entry, "URL", and it works. Base `release_25.1` at `41ee2dc2dd0`, two commits:

1. **Baseline tests:** every entry of the menu adds a column, for the four other sources of rows.
2. **Fix:** the entry is called `uri`, as in the rule and in the first column. "URL (deferred)" is gone, because a remote file has only one URL.

The new Jest test uses the real menu and editor. It removes the first rules, adds every entry, and checks the cells. For remote files it fails without the fix, because the menu has two entries. All 5 cases pass with it, and so do prettier and ESLint.

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/rule_builder_metadata_url_25_1/differential-review/snapshots/20270101T224503Z-implementation-3df7aa2333eb.json
  implementation @ 3df7aa2333eb vs origin/release_25.1 (merge-base 41ee2dc2dd02)
  first snapshot: 2 commits, 2 files, 2 hunks
```
