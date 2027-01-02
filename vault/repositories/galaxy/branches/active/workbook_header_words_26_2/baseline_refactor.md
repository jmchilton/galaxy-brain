# Refactoring of the base

Run via Claude Opus 5.6 at low effort.

One small refactoring comes before the fixes: "List the metadata columns of import sheets by type". It turns the list of metadata columns into a list of their types, so that the parser of sample sheets can use it too. Nothing changes for users.

The first commit is a baseline as well. It adds the headers that Galaxy should keep reading to the shared specification, and passes with the old rule in Python and in TypeScript.

The rest stays in the fixes. The new keys in `rule_targets.yml` only mean something to the new rule, and the small helpers in the rule's code are part of it.
