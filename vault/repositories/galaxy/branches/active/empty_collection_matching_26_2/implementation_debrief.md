# Implementation debrief

One line in `matching.py`: `if self.linked_structure is None`. Plus a paragraph in `collection_semantics` (yml and regenerated page) saying empty collections follow the same matching rule.

## What changes

| Linked inputs | Before | After |
|---|---|---|
| Workflow step: empty `list` first, non-empty `list` second | invocation fails with no details | fails with "Cannot match collection types." |
| Workflow step: the other order | "Cannot match collection types." | same |
| Tool: empty `list` and empty `list:paired`, either order | 200; the output takes the second input's type | 400, "Cannot match collection types." |
| Tool: empty and non-empty `list` | refused earlier, "these should be of equal length" | same |
| Two empty `list`s | 0 jobs, empty `list` | same |

The third row is the one existing users could notice: a request that succeeded with no jobs is now refused.

## Tests

- New unit (6 cases, 5 red on the base), tool API (3, 2 red) and workflow API (2, 1 red) tests. The workflow test is copied unchanged from `collection_matching_typing`, so the merge forward should agree with it.
- With the fix: 267 unit tests (dataset collections, workflow modules, tool execution) and the map-over, linking and empty-list API tests pass.
- Run with a virtualenv borrowed from another worktree, slightly older than this base's pins. Fork CI is the check on that.

## Not done

- No independent review, hardening or polish yet.
- The API reports the workflow failure as `unexpected_failure`; only the details improved.
