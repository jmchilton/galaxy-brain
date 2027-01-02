# Debrief: the upload form pairs files by their order

Recommendation: post, and build the fix on [`upload_list_unique_names_26_1`](../../../branches/active/upload_list_unique_names_26_1/index.md).

## Result

The finding in [raw.md](raw.md) is right. Checked on 2027-01-02:

| What | How | Where |
| --- | --- | --- |
| The pairs in the proposal's table, in the form and in the list builder | [reproduce_pairs.test.ts](reproduce_pairs.test.ts), with the functions that build the request and pair the files | `release_26.2` (`c714fe5b5`) and `upload_list_unique_names_26_1`. `dev` (`f7bed96c7b2`) has the same two files as 26.2 |
| For four files sorted from Z to A: a list that is `ok`, forward and reverse swapped, all datasets called `forward` or `reverse`, no file name and no source | [test_reproduce_names.py](test_reproduce_names.py) sends the form's own [request](request.json) to a real server ([result](result_26_2.json)) | `release_26.2` |
| With `created_from_basename` in the same request, Galaxy keeps the file names | Same test | Same |
| No warning, and the preview | Read. The browser runs on 26.2 rc1 in [raw.md](raw.md) | 26.1, 26.2, `dev` |
| 26.0 and 26.1 pair in the same way | Read | Betas of the same form |

The finding misses two things:

- **Sorting from Z to A swaps every pair.** With `_1` and `_2`, the names of the pairs are then the normal ones, so nothing in the list hints at it.
- **Adding the R1 files first and the R2 files after them** mixes samples without any file missing.

## Bug or design?

- **Pairing by order is a design choice.** The form says so, and [#21338](https://github.com/galaxyproject/galaxy/pull/21338), which added it, checks only for an odd number of files. But its description promises more: "Common paired-end naming conventions are detected where applicable". Only the names of the pairs use that. No discussion of order against name was found in the PRs, in #21670 or in the feedback in discussion #21340.
- **Saying nothing when the names disagree is the bug.** The form already looks at these names to name the pair. The form that it replaced in 26.2 paired by name.
- **Losing the file names is a side effect of [#21855](https://github.com/galaxyproject/galaxy/pull/21855).** In 26.0 the files were uploaded under their own names and put into a list afterwards. Nobody discussed it. The list builders keep the names too.

## What Galaxy has already

| Part | Use for this form |
| --- | --- |
| `COMMON_FILTERS` in `pairing.ts` | The marks for the check. John asked in the review of #21855 to use these, which are kept in step with the server, and no second set |
| `autoPairWithCommonFilters` in `pairing.ts` | Only for a "Pair by name" button. It guesses one kind of mark for all files, and has the gaps listed in the proposal |
| `useUploadTableSorting` (26.2, [#24394](https://github.com/galaxyproject/galaxy/pull/24394)) | The order of the table is the order of the pairs, so such a button only has to reorder the items. 26.1 doesn't have it: there, sorting changes only the display |
| `AutoPairing.vue` | Made for the builders, with boxes for the filters. Too much for this form |
| `auto_pairing.py` | The same rules on the server. The form doesn't need it |

## What is left after `upload_list_unique_names_26_1`

All of it. That branch shows the name of each pair in the preview. This helps only when the name is odd, such as `S`. It doesn't compare names, and the datasets are still called `forward` and `reverse`.

The fix should still build on it. The branch rewrites `buildPairedElements`, moves the naming to `getPairNames` in `collectionElements.ts` and changes the preview, which are the places to change here. A separate branch would conflict with all three.

[`paired_list_identifier_only_extension`](../paired_list_identifier_only_extension/index.md) (pairs called `.fastq`) is about the names of pairs. Mixed pairs often get such a name, but neither fixes the other.

## Possible fixes, from small to large

| Fix | Helps with | Cost for people who order files on purpose |
| --- | --- | --- |
| Send the file names (`created_from_basename`) | Finding a mistake afterwards | None |
| **Warn about pairs that don't match (proposed, with the one above)** | All three rows of the table | A hint they can ignore |
| "Pair by name" button | The same, with one click | None until they click |
| Sort by name for a List of Pairs | Mixed order, not missing files | Their order is lost |
| Always pair by name | All three rows | Can't pair files with different names. Some names that work today fail |

## Choices for John

1. **A warning only, or pairing by name?** I recommend the warning, and the button later if people want it. Pairing by name has its own mistakes: `wt_1_1` with `wt_2_1`, and finding 34 (`culture_1` with `culture_2`).
2. **Keep the file names in `created_from_basename`, or as the names of the datasets?** I recommend the first. The names of the datasets are also the names in the pair, so the second needs a change on the server.
3. **Bug for 26.2, or enhancement for `dev`?** I recommend a bug for 26.2, where this form becomes the only one. In 26.1 the message couldn't suggest sorting.
4. **Is `_fwd`/`_rev` worth adding to the check?** It avoids one false alarm. `COMMON_FILTERS` is shared with the server, so it would be added on both sides, or left out.

## For the implementer

- The preview scrolls after 200 px. Put the number of doubtful pairs above it.
- Show the hint also when the name field is still empty, as the preview does.
- `created_from_basename` also changes the file name that tools described in CWL or YAML see: the original name instead of `forward`. That looks right, but it needs a test.
- Files from a data library keep their names already. They need only the warning.

## Duplicates

None in Galaxy's issues and PRs, open and closed, or in the galaxy-brain records. The nearest is [#24363](https://github.com/galaxyproject/galaxy/issues/24363), fixed in 26.2: sorting the table didn't change the pairs.

## Review

A fresh subagent checked the proposal against the code of 26.0 to `dev` and the cited PRs, and edited it. It found no duplicate and calls the premise fair. It found a gap in the check (`s_12_1` and `s_12_2`), listed the false alarms that remain, and toned down what was said about the names. I corrected one of its sentences afterwards: swapped `_R1`/`_R2` files get an odd name.

The proposed fix itself hasn't been tried.
