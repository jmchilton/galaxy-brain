**Recommendation: keep the scope as it is.** With the column definitions added, the table of remote files can be rebuilt completely from the menus. Nothing else found is both a real problem in the code this branch touches and missing from the other open branches.

Run via opus at default effort.

Reviewed: `2828ff13050` against `origin/release_25.1`. Read, not run, apart from trial merges. This is the second evaluation. The [first one](earlier_drafts/1/scope_evaluation.md) asked for the definitions. The branch has about 10 changed lines of code and an 87-line test, so there is nothing to split.

## As implemented (recommended)

The metadata menu offers a working "URL" entry for remote files, and eight column definitions are now offered for them too.

| Pros | Cons |
| --- | --- |
| <ul><li>Column and definition can both be added again, so the import works after **Reset**</li><li>Genome, type, tags, info and collection names can come from the table, as for the other sources of files</li><li>Merges without conflict with the three other open 25.1 branches</li></ul> | <ul><li>Still a small PR for a rarely used menu</li><li>"Info" has no effect for collections in 25.1, whatever the source</li></ul> |

**For the merge forward:** 26.0 and 26.1 merge cleanly. 26.2 and `dev` conflict in `rule_target_models.py`, because comments were added to the list of sources there. Keep the comments and the `remote_files` line. Without that line, the server refuses `rule_targets.yml`.

## Smaller: only the "URL" definition

| Pros | Cons |
| --- | --- |
| <ul><li>Exactly the reported problem</li></ul> | <ul><li>Seven definitions that work would stay hidden, for no reason</li><li>Saves only seven lines of YAML</li></ul> |

No.

## Expand: "Reset" brings back the starting rules

"Reset" empties the rules and the column definitions. For every source except a pasted table, the grid is then empty and the starting rules must be added by hand.

| Pros | Cons |
| --- | --- |
| <ul><li>One click instead of adding the column and its definition again</li><li>Would help history datasets, FTP files and library datasets too</li></ul> | <ul><li>Changes what the button does for every source, also in **Apply Rules**, where it's unclear whether saved rules should come back</li><li>Works this way since 2018, and a short search found no issue about it</li><li>No longer a dead end for remote files, thanks to this branch</li></ul> |

Not here. It's a design choice, better made on `dev`.

## Expand: "Reset" in the JSON source view

That button does nothing: its click handler was lost in 2018 (`847695a1624`), and it's still missing in `dev`.

| Pros | Cons |
| --- | --- |
| <ul><li>A real bug, and a fix of a few words in the same file</li></ul> | <ul><li>Nothing to do with remote files or the menus</li><li>"Cancel" next to it also discards the edits</li></ul> |

Not here. Worth a small fix of its own.

## Left out before, still right

The reasons are in the [first evaluation](earlier_drafts/1/scope_evaluation.md) and the [debrief](implementation_rescope_debrief.md).

| Option | Why not here |
| --- | --- |
| Checksum definitions | A list of files has no checksums |
| "Deferred URL" | In 25.1 the later download doesn't get the user's details. Fits 26.0 or later |
| "Apply" with nothing chosen | In `rule_builder_empty_identifiers_25_1` |
| Import button that stays enabled | In two open branches |
| One table for default rules and menu | A cleanup for `dev` |
| "Info" of collections | A server gap for every source. `dev` has the fix (`d3d42f35442`), which could be backported on its own |
