Fix the rule builder's menus for remote files (**Choose from repository**) - the "URL" column and its definition can now be added from the menus.

Importing such files works as long as the starting rules stay as they are. After **Reset**, or after removing the "URL" column or its definition, the menus for adding columns and definitions can't bring it back. You have to start again, edit the rules as JSON, or have suitable rules under "Recently used rules". The "URL" menu entry has never worked since it was added in 2020.

| For remote files | Before | Now |
| --- | --- | --- |
| **Column → Add Column from Metadata → URL** | ❌ "Unknown metadata type [url]" | ✅ adds the URLs |
| The same menu, **URL (deferred)** | ❌ "Unknown metadata type [url_deferred]" | removed |
| **Add Definition**, for datasets, after **Reset** | ❌ only "Name" | ✅ also "URL", "Genome", "Type", "Info" and the three kinds of tags |
| **Add Definition**, for collections, after **Reset** | ❌ only the identifiers and pair indicators | ✅ also "Collection Name" and the ones above, except "Name" and "Name Tag" |
| **Reset**, then add the column and its definition again | ❌ **Upload** stays disabled | ✅ the files are imported |

***"URL (deferred)" never added the URLs, so nothing that worked is removed.*** The "Deferred URL" definition still isn't offered for remote files.

***Only remote files change, in the upload window and in the rule-based import wizard.*** The menus for pasted tables, **Import FTP files**, datasets, libraries and collections stay the same.

<details><summary>Why it went wrong, and a limit of "Info"</summary>

- **The menu** used the names `url` and `url_deferred`, but the rule only knows the URL of a remote file as `uri`. The starting rules use the right name.
- **The definitions** list the sources they are offered for in `rule_targets.yml`, and `remote_files` was missing there. The server checks that file against a list of sources, so the name is added to that list too.

"Info" is offered for collections too, but Galaxy 25.1 ignores it there, whatever the source of the files. This PR doesn't change that.

</details>

## Merge Forward Advice

**`release_26.0` and `release_26.1`:** no conflicts. **`release_26.2` and `dev`:** one small conflict in `rule_target_models.py`. Keep their comments and add the line `"remote_files"`. Without it, the server refuses `rule_targets.yml`.

`RuleCollectionBuilderMetadata.test.js` uses Jest and has to be adapted to Vitest from 26.0 on. Git doesn't point that out.

## Risks

Risks are minimal - this change doesn't lock Galaxy into particular difficult to change choices (a two-way door).

## Context

Alternative kept on 🌿[rule_builder_metadata_url_25_1_alt_original_scope](https://github.com/jmchilton/galaxy/tree/rule_builder_metadata_url_25_1_alt_original_scope) - only the metadata menu, so **Upload** still stays disabled after **Reset**. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>The scope stays as it is, after one expansion.</summary>

The expansion added the column definitions. Left out: **Reset** bringing back the starting rules, which is a design choice for `dev`, and the **Reset** button of the JSON view, which does nothing and needs a fix of its own.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/rule_builder_metadata_url_25_1/scope_evaluation/). Run via opus at default effort.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>Nothing to change.</summary>

The form already filters the definitions by source, so the branch only fills in the missing one and adds no condition.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/rule_builder_metadata_url_25_1/thermo_nuclear_review/). Run via opus at default effort.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>Each of the two fixes has a test that fails without it.</summary>

The tests click the real menus and read the real definitions. The other four pass with and without the fixes, and cover the other sources.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/rule_builder_metadata_url_25_1/test_challenges_debrief/). Run via opus at default effort.

</details>

### ✅ Second Frontier Model Review

<details><summary>Two findings, both older than this PR and not changed.</summary>

- A collection named `toString` is left out of the import.
- After **Reset**, adding the "URL" definition before the column enables **Upload**. A click then only shows a message.

It read the code and ran nothing.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/rule_builder_metadata_url_25_1/codex_review/). Run via gpt-6.2-sol at high effort.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>None needed.</summary>

Both fixes only correct or add names in existing lists. The baseline tests come first.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/rule_builder_metadata_url_25_1/baseline_refactor/). Run via opus at default effort.

</details>

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All six items pass.</summary>

- [x] What does the user see when it fails? A red message under the rule, or a page saying "A problem was encountered." with the reason; "Apply" with nothing chosen shows no message, as before.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, they click the real menus and check the new cells and the "Upload" button.
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, `daae8b9e9ba` has only tests.
- [x] Are the comments free of excess archeology? Yes, the diff adds no comments.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/rule_builder_metadata_url_25_1/pr_checklist/). Run via Claude Opus 5.6 at default effort.

</details>

## How to test the changes?

- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).
- [x] Instructions for manual testing are as follows:

<details><summary>Manual testing</summary>

This needs a file source with a folder of files.

1. Open **Upload**, then the **Rule-based** tab. Keep **Upload type** on Datasets. Click **Choose from repository**, select a folder and click **Build**.
2. Click **Reset**. The table is empty and **Upload** is disabled.
3. Choose **Column**, then **Add Column from Metadata**. Select "URL" and click **Apply**. The URLs appear.
4. Choose **Rules**, then **Add / Modify Column Definitions**. Click **Add Definition**, choose "URL" and click **Apply**.
5. Click **Upload**. The files appear in the history.

Checked in a browser with two files, for datasets with a "Name Tag" and for collections with a "Collection Name". The files were imported. Without the fix, step 3 gives the error, and step 4 offers only "Name".

</details>

## License

- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
