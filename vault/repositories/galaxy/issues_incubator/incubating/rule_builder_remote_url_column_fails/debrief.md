# Debrief: "URL" in the metadata menu for remote files

## Result

The claim is right, for both entries. Checked on 2027-01-01 without a server, with the real form in client unit tests:

| Claim | Result | How |
| --- | --- | --- |
| "URL" and "URL (deferred)" always fail for remote files | ✅ on 25.1 and `dev` | [Test for `dev`](reproduce_metadata_menu.test.js), and a Jest version on 25.1 that isn't kept |
| Other sources of rows have such entries too | ❌ all others work | The same test goes through every entry for every source, on `dev` |
| The first column can't be brought back from the menu | ✅ | The same test. Writing `uri` in the JSON source works |
| The import is blocked | ✅ on `dev`. On 25.1 only after another change | The same tests. On 25.1 the button stays enabled right after the rule is added, although the error is shown. 26.0 and 26.1 use the same version of Vue, but weren't run |
| The proposed change fixes it | ✅ on `dev` | Tried in a scratch copy: the entry adds the URL and the import stays enabled |

The menu and the rule are the same text in 25.1, 26.0, 26.1, 26.2 and `dev` (compared). Nothing was seen in a browser.

- **Since when:** #9888 (20.09) brought `uri` in the rule and the first column, but `url` in the menu. #12533 (22.05) added `url_deferred`. It never worked.
- **Duplicates:** none in the issues and PRs of `galaxyproject/galaxy`, or in the galaxy-brain records.

## Saved rules, workflows and the server

- **Recently used rules** are kept in the browser. Up to 26.1 one with `url` can have been saved, because the import can start despite the error. It has never worked, so no migration is needed.
- **Workflows and Apply Rules** start from a collection, where the menu doesn't offer these entries.
- **The server** doesn't know `url`, `url_deferred` or `uri`, nor `hid`, `name` or `path`. It doesn't need to, because imports apply their rules in the browser. A hand-written rule with one of them passes `has_errors` and then fails with `UnboundLocalError` in `rules_dsl.py` (ran, 25.1 and `dev`). A clear message would be better, but that's a separate small point.
- **The shared specification** (`rules_dsl_spec.yml`) tests only identifiers, indices and tags, so it can't catch this. `uri` doesn't belong in it while the server doesn't know it.

## Why it is too small

The URLs are in the table from the start, so the menu is only needed after that column was removed, and there are ways around it. The fix is one line in place of two.

## For the implementer

- **Base:** 25.1, the oldest supported release. The test needs Jest there and Vitest from 26.0, so it changes on the way to `dev`.
- **Choice:** correct the menu (proposed) or let the rule accept the other names. Dropping "URL (deferred)" loses nothing.
- **Test:** the last one in the reproduction, turned around, and the one that goes through all entries.
- **Other branches:** none fixes it. Trial merges of the change into `RuleCollectionBuilder.vue` have no conflict with `rule_builder_empty_identifiers_25_1`, `import_checksum_columns_25_1`, `optional_pair_lone_files_25_1` (at `f8644a669d8`) and `fetch_import_failures_26_2`.

## Seen on the way, not part of this

- **"Apply" with nothing chosen** in the same menu throws an error in the form, for every source (ran on `dev`). `rule_builder_empty_identifiers_25_1` changes how such errors are handled; whether it covers this one wasn't run.
- **The button that stays enabled** up to 26.1 concerns every failing rule. The same branch keeps the errors apart from the rules.
- **"Deferred URL"** can't be chosen as a column definition for remote files, because `rule_targets.yml` limits it to pasted tables (read).

## Review

A fresh subagent checked the description against the code and the PRs, without running anything. It found no wrong premise and no duplicate. It corrected the steps, the sources that still exist in each release, the name "Deferred URL", and "empty menu" (nothing is selected). Its text said that an import with such a rule can't be started. The run on 25.1 showed otherwise afterwards, so that was corrected.
