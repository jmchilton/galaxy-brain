Fix files missing from lists made with "Optional Paired-end Indicator" - the rule builder keeps a file without a partner as `unpaired`, or says what is wrong before anything is imported.

This indicator is for lists where some samples have two files and others only one. Its help text says that a forward file without a partner becomes `unpaired`. Instead, the sample ended up empty. The import succeeded, and nothing said that a file was missing from the list.

| The sample has | Before | Now |
| --- | --- | --- |
| **Links, FTP and repository files** | | |
| A forward and a reverse file | ✅ both files | ✅ both files |
| Only a forward file | ❌ an empty sample | ✅ `unpaired` |
| Only a reverse file | ❌ an empty sample | 🛑 named before the import |
| An unpaired file next to a forward or reverse file | ❌ a file is missing | 🛑 named before the import |
| **Datasets from the history** | | |
| Any of these, also complete pairs | ❌ stays on "Galaxy is waiting for collection creation" | the same as for links |
| **Apply Rules, if the result is one sample and not a list** | | |
| Only a forward file | ❌ an empty collection | ✅ `unpaired` |

The row for history datasets is about lists with one list identifier. With two or more, the list was built, but samples with one file were empty too.

![The rule builder names sample "a", which has only a reverse file, and the Upload button is disabled](screenshots/rules_samples_without_a_pair_1_message.png)

***New refusals: a sample with only a reverse file, one with an unpaired file next to a paired one, and any table with a failed rule.*** The first two lost a file before. A lone reverse file isn't made `unpaired` on purpose: more likely a file is missing or a row is wrong. If it really is single-end data, the indicator `unpaired` says so.

***A missing reverse file isn't reported. The forward file becomes `unpaired`, as the help text says.***

***Apply Rules still leaves out a lone reverse file without a message, and the API any lone forward or reverse file.*** Both also still lose a file if an unpaired one is next to a forward or reverse file. Refusing these changes what the API accepts, so that is planned as a separate change to the server, on `dev`.

***The normal "Paired-end Indicator" keeps its rules: a pair with only one file is still accepted.*** Lists that already exist aren't repaired, they have to be built again.

<details><summary>Other changes in the form</summary>

- **More problems are named before the click:** unknown or repeated pair indicators, repeated identifiers in a list, and columns that don't exist. They were refused before too, but only after the click, on an error page. In the wizards that page has no way back to the table.
- **A failed rule always disables the button.** Some failed rules didn't, so the form could import a table that the remaining rules had never changed.
- **The box with the problems can't be closed any more.** Once closed, it stayed hidden for new problems too, until all were solved.
- **In the wizards, the create button** no longer stays enabled from an earlier table.
- **Some messages already show while the columns are being chosen.** For example, a new indicator starts on column A, so its cells are reported as unknown until the right column is chosen.
- **The help text** now says that each reverse file needs a forward file.

</details>

<details><summary>Why it went wrong</summary>

The form had a step that should rename a lone `forward` file to `unpaired`. It was made for the data that the server uses, which looks different in the form:

- **Links:** the step only handled samples marked as `new_collection`, and those from links aren't. It also looked for the files by name, but in the form they are in an array.
- **History datasets:** the files are in a property with another name. With one list identifier, the step failed after the form had started to wait. With more, it never reached the samples.

Now the form groups the rows of the table by sample before it builds the request. The check and the request use the same groups, for links and for datasets, at any list depth.

On the server, Apply Rules already renamed such files inside lists, but not if the result was a single sample.

</details>

<details><summary>Reading it by commit</summary>

| Commits | What |
| --- | --- |
| `628ffaa56bf` | Tests that pass before the fix |
| `b763a853fb2`, `336eb452b7f`, `f8644a669d8` | Refactoring: read the indicators in one place, group the rows first, one list of problems for the button |
| `f0ed9e41ec3`, `252074f2bf9` | Failed rules, and the box that can't be closed |
| `eea43ff507e` | **The fix** |
| `9b08bcb96af` | The other identifier problems before the click |
| `cc7814b252d` | **Apply Rules** without a list. The only change to what the server does |

About 220 lines of code and 400 lines of tests. `RuleCollectionBuilder.vue` gets about 90 lines shorter.

</details>

## Merge Forward Advice

**`release_26.0` and `release_26.1`:** no conflicts. But `RuleCollectionBuilderPairs.test.js` has to be adapted from 26.0 on, and Git doesn't point that out. The client tests use Vitest there, and the form calls `fetchDatasetsToJobId` instead of `fetch`, so the mocks change too.

**`release_26.2` and `dev`:** small conflicts in `RuleCollectionBuilder.vue`, in the alert and, on `dev`, the imports. Take the new `GAlert`, but without `dismissible`. The browser test in `test_uploads.py` needs 26.2's steps for opening the upload form.

**🌿[rule_builder_empty_identifiers_25_1](https://github.com/jmchilton/galaxy/tree/rule_builder_empty_identifiers_25_1)** changes the same form. The second of the two to be merged has to change more than Git shows.

<details><summary>What the second one has to change</summary>

Git shows conflicts in these places:

- **Imports:** keep both sides.
- **Two lists of problems:** add `identifierProblems` only if `emptyCellMessages` is empty. Otherwise a row with an empty cell is reported twice, with different advice.
- **Failed rules:** use `ruleStatuses` from that branch in both `applyRules` and `validRules`, and drop `hasRuleError`. The same conflict has that branch's new `linkMappings`, which has to stay.

Git shows nothing for these:

- **`mappedColumnsExist`** is in the file twice. Delete one.
- **Its advice on empty cells** says that filtering out rows "can leave incomplete pairs". With the optional indicator, filtering out a reverse file now makes the forward file `unpaired`, and filtering out a forward file is refused. Check that the wording still fits.

</details>

## Risks

Risks are minimal - this change doesn't lock Galaxy into particular difficult to change choices (a two-way door).

<details><summary>Risk Details</summary>

- Two kinds of samples are refused that were imported before, mostly with a file missing.
- A table with a failed rule can't be imported any more, and Apply Rules can't save it.
- The form code that builds the request is rewritten on a release branch. Every collection that the form itself builds goes through it, also plain lists. Old and new code made the same requests from 600 random tables, apart from the changes described here.
- In Apply Rules, a single `paired_or_unpaired` collection that was empty now has an `unpaired` file, also when a saved workflow runs.
- The API accepts the same requests as before, and nothing has to be migrated to undo this.

</details>

<details><summary>Risk Review Advice</summary>

Please decide whether refusing a lone reverse file is right for a release. The alternative is to make it `unpaired` too, but then a missing forward file would pass as single-end data.

In the code, look most closely at `buildRequestElements` in `RuleCollectionBuilder.vue`. The messages are in `identifierProblems.ts`.

</details>

## Context

The indicator came with 🔀 #20288, in 25.1. Alternative kept on 🌿[optional_pair_lone_files_25_1_alt_original_scope](https://github.com/jmchilton/galaxy/tree/optional_pair_lone_files_25_1_alt_original_scope) - client only, and the other identifier problems still show after the click. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>The scope stays as it is, after one expansion.</summary>

The expansion added the other identifier problems before the click, and Apply Rules without a list. Left out: a check on the server, which is planned for `dev`, and a different bug with "Hide original elements" in the list wizard.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/optional_pair_lone_files_25_1/scope_evaluation/). Run via Claude Opus 5.6 at high effort.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>The checks of the identifiers moved to a file of their own, <code>identifierProblems.ts</code>.</summary>

Three checks for an error state in `createCollection` aren't needed any more. They stay, because removing them causes conflicts with 26.0 and 26.1. They can go on `dev`. `RuleCollectionBuilder.vue` still has over 2,000 lines.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/optional_pair_lone_files_25_1/thermo_nuclear_review/). Run via Claude Opus 5.6 at high effort.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>With the old form, nine of the 14 component tests fail, and the five baseline tests pass.</summary>

With the old server code, only the new API test fails. The component tests also noticed each of four changes made to break the form. Two things have no test: the message about columns that don't exist, and that the box can't be closed.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/optional_pair_lone_files_25_1/test_challenges_debrief/). Run via Claude Opus 5.6 at high effort.

</details>

### ✅ Second Frontier Model Review

<details><summary>Two findings, both also true without this PR, and not changed.</summary>

- **Apply Rules** still loses the unpaired file if a sample has both a forward and an unpaired file. The check on the server should refuse that.
- **A negative column number,** which can only be typed by hand in the source view, still fails after the click.

It read the code and ran nothing.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/optional_pair_lone_files_25_1/codex_review/). Run via gpt-6.2-sol at high effort.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>Baseline tests and three refactorings come before the changes in behavior.</summary>

They read the indicators in one place, group the rows before nesting them, and make the button follow the list of problems.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/optional_pair_lone_files_25_1/baseline_refactor/). Run via Claude Opus 5.6 at high effort.

</details>

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All six items pass.</summary>

- [x] What does the user see when it fails? The form names the samples that are wrong and says how to fix them, and the create button stays disabled. Apply Rules gives no such message for samples that don't fit together.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, they fill in the real form and check the collection it asks for, the messages and the button.
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, the first commit only adds tests.
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/optional_pair_lone_files_25_1/pr_checklist/). Run via Claude Opus 5.6 at high effort.

</details>

## How to test the changes?

- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).

<details><summary>What the tests cover</summary>

- **Component tests** of the requests that the form sends, its messages and its button.
- **An API test** of Apply Rules with a single forward file.
- **Two browser tests:** links with a lone reverse and a lone forward file, and a list with a lone file from history datasets.

</details>

- [x] Instructions for manual testing are as follows:

<details><summary>Manual testing</summary>

1. Open **Upload**, then the **Rule-based** tab. Set **Upload type** to **Collections**, paste this table and click **Build**:

   ```
   https://example.org/a_2.txt a 2
   https://example.org/b_1.txt b 1
   https://example.org/b_2.txt b 2
   https://example.org/c_1.txt c 1
   ```

2. Set column A as **Deferred URL**, B as **List Identifier(s)** and C as **Optional Paired-end Indicator**, and enter a name. The form names sample `a`, and **Upload** is disabled.
3. Filter out the first row: **Filter**, then **First or Last N Rows**, enter 1 and click **Apply**. The message is gone.
4. Click **Upload**. In the new list, `b` has two files and `c` has one, `unpaired`.

</details>

## License

- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
