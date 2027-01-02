# Rescope debrief

The first [scope evaluation](earlier_drafts/1/scope_evaluation.md) recommended a modest expansion, because the message tells users that their column names are gone but doesn't give them back. This is the first of the two expansions allowed. The original scope is kept as an [alt branch](alts/original_scope.md).

## What was added

- **A setting,** "Lines that start with #", with three choices: leave them out (the default, as today), cut them and keep the `#` at the start of the line (for column names), or cut them like all other lines (for values such as `#1F77B4`). Galaxy PR #1190 had a similar one. Its "Keep as-is" isn't offered, because the names would no longer fit the columns.
- **The last character.** `chomp` instead of `chop`, so a last line `500` without a line break isn't cut to `50`. This has no setting, and changes only such files.
- **Version 1.0.3,** listed as a safe update, so workflows with an older version run without a warning and get the default.
- **The loop of the script is simpler,** in its own commit before the change. The output is the same.

Two new tool tests cover the setting, and an API test covers the last character. A tool test can't, because its upload adds the line break.

## Where it differs from the evaluation

- The safe update starts at 1.0.1 instead of 1.0.2. Otherwise a workflow from before 2013 would be refused through the API because the setting is missing. 1.0.2 only added column ranges.
- The help says that a comment with the delimiter in it is cut too.

Both came from the [review](subagents/rescope_review.md).

## Snapshot

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/cut_reports_skipped_lines/differential-review/snapshots/20270102T133200Z-implementation-72e62662d0ef.json
  implementation @ 72e62662d0ef vs origin/dev (merge-base a6a05e651e65)
  since 20270102T131501Z-implementation-58d9fa4cb138:
    commits: 1 same, 0 rebased, 1 changed, 3 new, 0 dropped
    hunks:   0 carried, 1 changed, 9 new, 4 dropped
    new     7fa92e2727ae Drop the commented-out loop from the Cut script
    changed 95ea6d16e2de Cut reports how many lines starting with # it skipped (1 differing hunk)
    new     1523a447ae40 Keep the last character when Cut reads a file without a final newline
    new     72e62662d0ef Add a setting to Cut for lines that start with #
```
