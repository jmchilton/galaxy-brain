Fix files missing from lists made in the new upload form - with **Create a collection from these files**, files with the same name now all end up in the list.

Many tools give their results the same file name for every sample, such as `s1/quant.sf` and `s2/quant.sf`. Uploading two of these into a list gave a list with one file. The form still said "Collection created" and "2/2 completed", and the list was green:

| Before | Now |
| --- | --- |
| ![A list with 1 dataset](screenshots/same_names_before.png) | ![A list with 2 datasets](screenshots/same_names_now.png) |

Repeated names now get a number, and the form shows it before the upload starts:

![quant.sf becomes quant_1.sf](screenshots/same_names_form_list.png)

| Uploaded with the same name | Before | Now |
| --- | --- | --- |
| Two files or links, into a list | ❌ only the last one is in the list, the other one is hidden in the history | ✅ `quant.sf` and `quant_1.sf` |
| Two library datasets, into a list | ❌ no list: "Found duplicated element identifier name" | ✅ `1.bed` and `1_1.bed` |
| Two pairs called `reads`, into a list of pairs | ⚠️ `reads` and `reads_1`, but the form didn't say so | ✅ the same names, shown in the form |

⚠️ marks a result that is right but comes without notice.

***In 26.1 this form is an optional beta. From 26.2 on, it is the normal Upload.***

***This fixes the upload form only.*** Sample sheets lose samples with the same name too, and have their own branch (see Context). `POST /api/tools/fetch` still accepts repeated names and keeps one file of each, so scripts aren't protected by this.

***Names that come up only once aren't numbered.*** With `a.sf`, `a.sf` and `a_1.sf`, the second file becomes `a_2.sf`, and `a_1.sf` stays.

***Lists made before this aren't repaired.*** Their missing files are in the history, but hidden.

<details><summary>How names are chosen, and two smaller fixes</summary>

- **The number goes before the extension,** as in `a_1.fq.gz`. Galaxy takes the datatype of deferred data from the name.
- **For a list, the form shows only the names that get a number.** As before, it also removes folders and the `Galaxy5-[…]` prefix from uploaded files' names without saying so.
- **Pairs** get their numbers by the same rule, at the end of the name. Three pairs called `a`, `a` and `a_1` used to become `a`, `a_1` and `a_1_1`. They are now `a`, `a_2` and `a_1`.
- **Pasted texts without content** were counted as files, although they aren't uploaded. With three texts and an empty one, a list of pairs could be started, and the third text was dropped. Now **Start** is disabled.
- **The same local file** can be chosen again right after it was removed from the table. Before, nothing happened.

</details>

## Merge Forward Advice

This will conflict in `release_26.2` and `dev`, but the conflicts are easy to resolve. In `release_26.2` only the browser test conflicts. In `dev`, `CollectionCreationConfig.vue` (its imports) and its test file conflict too.

<details><summary>Advice for the merge</summary>

- **Keep the names decided before the list is reversed.** 26.2 reverses the files of a list before it sends them. If the names were chosen after that, the last file would keep the plain name instead of the first. They are chosen earlier, in `buildPreparedUpload`.
- **Browser test:** it goes to `test_upload_activity_collection.py`, with `_navigate_to_upload_method` and the selectors of `upload_activity` instead of `beta_upload`.
- **`LocalFileUpload.vue`:** the lines that reset the file input are the same as in 26.2.
- **Client tests:** the two new component tests have to be mounted the way Vue Test Utils 2 needs it, also where Git reports no conflict. `dev` already has a `CollectionCreationConfig.test.ts`. Keep the tests of both.

</details>

## Risks

Risks are minimal - this change doesn't lock Galaxy into particular difficult to change choices (a two-way door). Only the client changes, and the form of the number (`quant_1.sf`) can be changed later for new uploads.

## Context

Builds on 🔀 #21855, which added uploading straight into a collection. Related to 🌿[sample_sheet_unique_identifiers_25_1](https://github.com/jmchilton/galaxy/tree/sample_sheet_unique_identifiers_25_1), which fixes the same problem for sample sheets. Neither needs the other. Alternative kept on 🌿[upload_list_unique_names_26_1_alt_original_scope](https://github.com/jmchilton/galaxy/tree/upload_list_unique_names_26_1_alt_original_scope) - without the names of pairs in the form, and without the fix for choosing the same local file again. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>The scope stays as it is, after one expansion.</summary>

The expansion added the names of pairs to the form. Left out: showing names that are only cleaned up, which happens in every upload, and better names for pairs like `1.bed` and `2.bed`. Galaxy calls this pair `.bed`, which needs its own fix.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/upload_list_unique_names_26_1/scope_evaluation/). Run via Opus 5.6 at medium effort.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>Nothing has to change.</summary>

The form and the upload use the same functions for the names, so they can't disagree. The code that named pairs existed twice and is now in one place.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/upload_list_unique_names_26_1/thermo_nuclear_review/). Run via Opus 5.6 at medium effort.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>No changes needed.</summary>

The client tests check the names in the request and in the form. The browser test uploads three files with the same name, renames one of them, and compares the contents of the stored list. Choosing the same local file again has no client test, but the browser test needs it with Selenium.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/upload_list_unique_names_26_1/test_challenges_debrief/). Run via Opus 5.6 at medium effort.

</details>

### ✅ Second Frontier Model Review

<details><summary>Two of five findings led to changes.</summary>

- **Fixed:** with Selenium, choosing local files one after the other added the earlier ones again. The preview told users to change names that can't be changed.
- **Not changed:** names with a rare double extension such as `sample.source.py` get the number in the middle. Names of almost 255 characters can become too long, and the import then fails with an error. `processDirectBatch` doesn't number names, but only its own test calls it.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/upload_list_unique_names_26_1/codex_review/). Run via gpt-6.2-sol at high effort.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>Two refactorings come before the fixes that build on them.</summary>

One puts the naming of pairs in one place. The other builds the items of an upload once, for the form and for the upload. The baseline tests come first.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/upload_list_unique_names_26_1/baseline_refactor/). Run via Opus 5.6 at medium effort.

</details>

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All six items pass.</summary>

- [x] What does the user see when it fails? A red message in the form, on the upload progress page, or on the collection in the history; only a dropped connection shows no message. This PR changes none of these messages.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, they check the names in the request, the text in the form, and whether the upload can start.
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, `42bc8dada55` has only tests and comes first.
- [x] Are the comments free of excess archeology? Yes, they describe the code as it is now.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/upload_list_unique_names_26_1/pr_checklist/). Run via Claude Opus 5.6 at medium effort.

</details>

## How to test the changes?

- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).
- [x] Instructions for manual testing are as follows:

<details><summary>Manual testing</summary>

1. Open the beta upload form and choose **Paste Links/URLs**. In 26.1, "Beta Upload" is under **More** in the activity bar.
2. Add these two links:

   ```
   https://raw.githubusercontent.com/galaxyproject/galaxy/dev/README.rst
   https://raw.githubusercontent.com/galaxyproject/planemo/master/README.rst
   ```

3. Turn on **Create a collection from these files** and type a name. The form shows `README.rst → README_1.rst`.
4. Click **Start**. The list has two datasets. Without the fix, it has one.

Done in a browser with and without the fix, for these links, two local files, two library datasets and two pairs.

</details>

## License

- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
