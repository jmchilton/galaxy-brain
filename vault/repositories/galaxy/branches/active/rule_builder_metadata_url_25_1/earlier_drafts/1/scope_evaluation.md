**Recommendation: expand a little.** Keep the fix, and also offer the missing column definitions for remote files, "URL" first. Once the "URL" definition is removed, the form can't bring it back either: the same problem, one menu further on. It takes about 9 lines and a test. If that isn't wanted, the branch is fine as it is.

Run via opus at default effort.

Reviewed: `3df7aa2333e` against `origin/release_25.1`. Everything here was read, not run. The branch adds 72 lines, so there is nothing to split.

## As implemented

The metadata menu has one entry for remote files, `uri` labelled "URL". "URL (deferred)" is gone. A Jest test goes through every entry for every source.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes the reported problem completely</li><li>One name for one value</li><li>No conflict with the other open branches</li></ul> | <ul><li>Brings back the column, but not its definition, and the import needs both</li><li>A very small PR for a rarely used menu</li></ul> |

Dropping "URL (deferred)" is right. It never worked, and deferring is decided by the column definition.

## Expand: column definitions for remote files (recommended)

`rule_targets.yml` lists the sources each definition is offered for, and `remote_files` is in none of the lists. So remote files get only the identifiers (collections) or "Name" (datasets). Add it to `url`, `collection_name`, `tags`, `group_tags`, `name_tag`, `dbkey`, `file_type` and `info`.

| Pros | Cons |
| --- | --- |
| <ul><li>"URL" can be restored after it was removed or the rules were reset</li><li>Genome, type, tags and collection names can come from the file name, as for FTP files</li><li>The form already handles them: written into the JSON source, they are used</li><li>The file is the same in 25.1 to `dev`, and no open branch or issue found covers this</li></ul> | <ul><li>More a gap than a bug, apart from "URL"</li><li>Touches a file the server reads too</li></ul> |

<details><summary>Details</summary>

- **Two places:** `RuleBuilderModes` in `rule_target_models.py` must get `remote_files` too. Otherwise the server rejects the file, and workbooks break. `test_fetch_workbooks.py` loads it and would notice.
- **Why it's missing:** the lists are from 2018, remote files from 2020 (#9888). It looks forgotten, not decided.
- **Test:** in the new Jest file, remove the "URL" definition and add it again from the menu.
- **Leave out the checksums.** A list of files has none, and SHA512 is ignored until `import_checksum_columns_25_1` is merged.
- **Overlap:** `optional_pair_lone_files_25_1` changes a help text in the same file, a few lines above `collection_name`. Try the merge.
- **Smaller version:** only `url`. That completes the fix, and the rest could follow.

</details>

## Expand further: "Deferred URL" for remote files

| Pros | Cons |
| --- | --- |
| <ul><li>One more line in the same list</li><li>Useful for large files</li></ul> | <ul><li>In 25.1, deferred files are fetched later without the user's details, so sources that depend on the user probably fail then. 26.0 and later pass them on</li></ul> |

Not here. It fits a change for 26.0 or later, with a test that fetches such a file. The record's debrief names only this gap, but the one above is wider.

## Expand: "Apply" with nothing chosen

| Pros | Cons |
| --- | --- |
| <ul><li>Same menu, and the form breaks</li></ul> | <ul><li>`rule_builder_empty_identifiers_25_1` has it: it catches errors thrown by any rule and shows them with the rule (`87d472a0f66`)</li></ul> |

Leave it there. That branch is waiting for a decision. If the commit is dropped, this needs a fix of its own.

## Expand: the import button that stays enabled

| Pros | Cons |
| --- | --- |
| <ul><li>Affects every failing rule up to 26.1</li></ul> | <ul><li>Two branches have it already: `rule_builder_empty_identifiers_25_1` (`4cc63198180`) and `optional_pair_lone_files_25_1` (`f0ed9e41ec3`)</li></ul> |

Leave it out. A third version would only add conflicts. `import_checksum_columns_25_1` and `fetch_import_failures_26_2` have neither this nor the one above.

## Refactor: one table for the default rules and the menu

| Pros | Cons |
| --- | --- |
| <ul><li>A wrong name would show as soon as the form opens</li></ul> | <ul><li>Rewrites default rules that work</li><li>The rule keeps its own list of names</li><li>The new test already catches a wrong name</li></ul> |

Not here. I agree with the [quality review](thermo_nuclear_review.md): a cleanup for `dev`.

## Other options

- **Let the rule accept `url` and `url_deferred`:** no. Three names for one value, and no working rules use them.
- **A clear server error for unknown metadata names:** no. Only hand-written rules reach it, and it's a separate small fix in `rules_dsl.py`.
- **Contract:** nothing to take out. Testing all sources costs one line each and guards against the same mistake.
