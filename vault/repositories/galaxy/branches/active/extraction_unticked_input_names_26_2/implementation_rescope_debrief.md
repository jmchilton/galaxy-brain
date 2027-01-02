# Re-scope debrief

The [scope evaluation](earlier_drafts/1/scope_evaluation.md) of the first version said to expand. Both additions are in the same form, and both are about names that the form chooses.

| Added | Why |
| --- | --- |
| Starred outputs with the same label: the second gets a number | Starring the outputs of two runs of a tool on one dataset disabled **Create Workflow**, though the user had typed no label. From a notebook, the form could open that way. |
| A message when a rename adds a number | The form only said "Input renamed", also if the name stayed `Table (2)`. |

A label that the **user** types is still refused, with a message, if it is taken. This is so for outputs and steps, as before.

## What the review changed

The [review](subagents/rescope_review.md) found one case that the expansion had made worse. A tool's card lists an output and its copies in the same history, which are one workflow output. With two stars, the form used to block. With numbers it let the user go on, and the server refused. Now only one of them can have a star: starring one takes the star from the other.

Long labels are now cut without splitting an emoji, because the cut label is sent to the server.

## Commits

- `d83c05a9aad`: labels of starred outputs, and the message
- `92cbdddba5a`: browser test with two real runs of a tool
- `e7f2b6a8c00`: an output and its copy

The first version is kept as [`…_alt_original_scope`](alts/original_scope.md). Everything was reviewed again after this; the first reviews are in [`earlier_drafts/1`](earlier_drafts/1/).

## Snapshot

```
created .../differential-review/snapshots/20270102T165502Z-implementation-e7f2b6a8c007.json
  implementation @ e7f2b6a8c007 vs origin/release_26.2 (merge-base 11dcd0b704f7)
  since 20270102T161428Z-implementation-aa6b703a28e4:
    commits: 4 same, 0 rebased, 0 changed, 7 new, 0 dropped
    hunks:   5 carried, 7 changed, 16 new, 7 dropped
```
