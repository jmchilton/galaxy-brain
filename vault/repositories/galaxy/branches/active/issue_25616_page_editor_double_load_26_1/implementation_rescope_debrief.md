The branch grew from a client-only race fix to a restructure of the page store and views, plus a small API fix. The reviews drove this, not the scope evaluation, which ran afterwards.

- **Why:** the narrow fix made copied invocation reports lose their text, and Codex and the quality review found more ways for shared state to put text, copies or answers in the wrong place. They came from the same design, so patching each one would have added guards without removing the cause.
- **What changed:** single pages no longer load the list, creating a page no longer goes through the open page's state, and the server keeps submitted text. See [thermo_nuclear_review.md](thermo_nuclear_review.md).
- **Reviewed again:** [subagents/rescope_review.md](subagents/rescope_review.md). All tests were rerun on the new scope.
- **The narrow version** is [an alt](alts/original_scope.md) with a known defect.
