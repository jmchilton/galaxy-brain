# Re-scope debrief

The branch now also offers the column definitions for remote files, as the [first scope evaluation](earlier_drafts/1/scope_evaluation.md) recommended. Version before: [original scope](alts/original_scope.md).

**Why:** an import needs the "URL" column and its definition. After the first fix only the column could be added again. After **Reset**, or once the definition was removed, the import stayed disabled. None of the definitions with a list of sources named remote files.

**What:** one commit, `2828ff13050`. `remote_files` is now in the lists of "URL", "Collection Name", "Name Tag", the two other tags, "Genome", "Type" and "Info" in `rule_targets.yml`, and in the type that the server checks this file with. A Jest test resets the form, adds the URL column and its definition again, and checks that the import is enabled. It fails without the commit.

**Left out:**

- Checksums: a list of files has none.
- "Deferred URL": better from 26.0 on, see the evaluation.
- "FTP Path": remote files are addressed by URL.

The [review](subagents/rescope_review.md) asked for no change. "Info" is offered for collections too, but the 25.1 server ignores it there, whatever the source. `dev` has the fix (`d3d42f35442`).

Tests: 6 Jest and 35 Python tests (workbooks and column targets) pass.

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/rule_builder_metadata_url_25_1/differential-review/snapshots/20270101T225521Z-implementation-2828ff130506.json
  implementation @ 2828ff130506 vs origin/release_25.1 (merge-base 41ee2dc2dd02)
  since 20270101T224503Z-implementation-3df7aa2333eb:
    commits: 2 same, 0 rebased, 0 changed, 1 new, 0 dropped
    hunks:   1 carried, 1 changed, 9 new, 0 dropped
    new     2828ff130506 Offer the column definitions of the rule builder for remote files
```
