# Implementation debrief

**STATUS: READY.** The last scope evaluation keeps the scope, and no review left anything that blocks the branch.

Base `release_26.1` (`95e65deeee1`), head `8daf3d6e5ae`, 8 commits, pushed. No PR, and the [prepared issue](../../../issues_incubator/incubating/sample_sheet_repeated_identifiers/index.md) isn't filed. Client only.

## What it does

In the upload form, "Create a collection from these files" kept only one of several files with the same name in a flat list, and the import said it worked.

- **All files are kept.** Repeated names get a number: `quant.sf`, `quant_1.sf`. This works for all five ways to add files.
- **The form shows the changed names before the upload starts.** The user can type another name, and the preview follows. Typed names are cleaned up and numbered like the others.
- **Names that come up once are never numbered.** With `a.sf`, `a.sf` and `a_1.sf`, the second becomes `a_2.sf`.
- **Lists of pairs** already numbered their names. The preview now shows the name of each pair.
- **Library datasets** with the same name were copied, and then the collection failed with an error. They are numbered too.

Two smaller bugs in the same form are fixed: pasted texts without content were counted as files, which could hide that the last text of a list of pairs is dropped, and a local file couldn't be chosen again right after it was removed.

## Questions for John

| Question | My recommendation |
| --- | --- |
| Is `quant_1.sf` the right form for a repeated name? | **Yes.** Pairs already use `_1`. The number goes before the extension, because Galaxy sometimes takes the datatype from the name |
| Is `release_26.1` the right base? | **Yes, while it takes PRs.** It is the oldest release with this form, and merged PRs on 2027-01-01 |
| Should `POST /api/tools/fetch` refuse repeated names in a list? It still keeps one file of each name, for scripts and other forms | **Yes, as a separate change on `dev`.** It changes what the API accepts |
| Should this branch share its numbering with `sample_sheet_unique_identifiers_25_1`? | **Later,** when both are in one release. Neither depends on the other now |
| Three pairs named `a`, `a` and `a_1` became `a`, `a_1` and `a_1_1`, and now become `a`, `a_2` and `a_1`. Is that fine? | **Yes.** It is the same rule as for files, and has its own commit |

## Scope

One of two allowed expansions was used.

| Evaluation | Result | Version before it |
| --- | --- | --- |
| [First](earlier_drafts/1/scope_evaluation.md) | Expanded: [show the names of pairs](implementation_rescope_debrief.md) | [original scope](alts/original_scope.md) |
| [Second](scope_evaluation.md) | As implemented | – |

## Merging

Trial merges of `8daf3d6e5ae`:

| With | Conflicts |
| --- | --- |
| `release_26.2` | The browser test |
| `dev` | The browser test, `CollectionCreationConfig.vue` and its test |
| `fetch_import_failures_26_2` | The browser test. `invocations.py` conflicts with plain `release_26.1` too |
| `collection_bad_checksum_25_1`, `sample_sheet_unique_identifiers_25_1` | Only files that conflict with plain `release_26.1` too |

- **Browser test:** in 26.2 the file is `test_upload_activity_collection.py`, and the selectors are under `upload_activity` instead of `beta_upload`. Use `_navigate_to_upload_method` there, and `self.components.upload_activity.numbered_list_file`.
- **Client tests:** 26.2 uses Vue Test Utils 2, so the two new component tests need its way of mounting (`global`, `props`, `setValue`), even where nothing conflicts.
- **`dev` already has a `CollectionCreationConfig.test.ts`:** keep both sets of tests. In the component, the conflict is in the imports.
- **Order of the list:** 26.2 reverses the files before it sends them. The names are decided before that, so the first file keeps the plain name. Keep it that way.
- **With `sample_sheet_unique_identifiers_25_1`:** it numbers names in `client/src/components/Collections/sheet/identifiers.ts`. It could use `numberRepeatedNames` from `client/src/composables/upload/collectionElements.ts`.

## Found on the way, not in this branch

- **Pairs that only share an extension get a poor name:** `1.bed` and `2.bed` become `.bed`. There is a [prepared issue](../../../issues_incubator/incubating/paired_list_identifier_only_extension/index.md). The new preview makes it easier to see.
- **Cleaned names aren't shown:** the form stores `s1/quant.sf` as `quant.sf`, with or without a collection, and doesn't say so.
- **`processDirectBatch`** is only called by its own test, and doesn't number names. It could be removed.

## Checks

| | Result |
| --- | --- |
| Client tests of the upload form | 158 pass at the head, and each commit passes its own. Without the fixes, 15 of the new or changed ones fail |
| Browser tests, `test_beta_upload_collection.py` | 3 of 3 pass with Playwright and with Selenium, with CI's strict check. The new one compares the contents of all files |
| Types, lint, formatting | `vue-tsc`, ESLint, prettier, black, isort and ruff pass. Mypy reports 8 errors, all in `framework.py`, which the branch doesn't change |
| CI on the fork | Queued on 2027-01-02, no result yet |

After the two full browser runs, only a comment and a screenshot line were added. The test with that line passed again.

Not run: the performance step, as the branch has no queries, endpoints or polling. After the expansion, the browser tests weren't polished again, as only a screenshot line changed.

`test_batch_input_labels_dropped_collection_elements` can fail in the Playwright run. That is a problem of the test, and [#25646](https://github.com/galaxyproject/galaxy/pull/25646) fixes it.

## Snapshot

```
created vault/repositories/galaxy/branches/active/upload_list_unique_names_26_1/differential-review/snapshots/20270102T003647Z-hardening-8daf3d6e5ae7.json
  hardening @ 8daf3d6e5ae7 vs origin/release_26.1 (merge-base 95e65deeee1c)
  since 20270101T233755Z-implementation-88fd3a3345f2:
    commits: 0 same, 0 rebased, 3 changed, 5 new, 0 dropped
    hunks:   9 carried, 9 changed, 20 new, 9 dropped
    changed 42bc8dada552 Baseline tests for collections made in the upload form (1 differing hunk)
    new     2d55daa7ae4e Let users choose the same local file again in the upload form
    new     e183239cdf27 Name the pairs of a list in one place
    new     f0cd680a679a Build the items of an upload once
    changed f4c6d31cace3 Leave pasted texts without content out of the collection settings (3 differing hunks)
    new     dadf1b9c2f3c Keep the name of a pair if it comes up once
    changed dd49897c80df Keep all files of a list when some have the same name (12 differing hunks)
    new     8daf3d6e5ae7 Show the names of pairs before the upload starts
```
