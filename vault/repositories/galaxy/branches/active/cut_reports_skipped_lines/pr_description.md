Make the Cut tool say how many lines starting with `#` it leaves out, and let users keep them - often that line holds the column names.

Cutting `c1,c3` from a small table:

| | Input | Before | Now, by default | Now, if the line is kept |
| --- | --- | --- | --- | --- |
| **Table** | `#KEY⇥a⇥b`<br>`G1⇥1⇥2`<br>`G2⇥3⇥4` | `G1⇥2`<br>`G2⇥4` | `G1⇥2`<br>`G2⇥4` | `#KEY⇥b`<br>`G1⇥2`<br>`G2⇥4` |
| **Message** | | none | `Skipped 1 line(s) starting with #` | none needed |

Until now, the job was green, and neither the help nor the job mentioned the missing line. The next tool may then read the `G1` line as the header, so a row of data is lost too. Such headers are common: VCF files have `#CHROM`, ABRicate writes `#FILE`, and Column join writes `#KEY`.

This PR changes three things:

1. **The message,** and sentences in the help.
2. **A setting,** "Lines that start with #". Its default is what Cut does today.
3. **A bug fix:** Cut no longer loses the last character of a file that has no line break at its end.

***The third one can change the output of existing workflows:*** if an input has no final line break and its last column is cut, the last value now comes out whole. A last value of `500` became `50` before, without a message. ***Apart from that, existing workflows give the same output as before.***

## The message and the setting

| The output dataset, by default | The same table with the line kept |
| --- | --- |
| ![The expanded output dataset shows "Skipped 1 line(s) starting with #"](screenshots/message.png) | ![The output starts with the line #KEY, b](screenshots/names_kept.png) |

![The setting "Lines that start with #" with its three choices](screenshots/setting.png)

- **Cut them, and keep the # at the start of the line** is for column names. The `#` stays in front even if other columns are cut. Lines with only one column, such as `##fileformat=VCFv4.1`, are kept whole.
- **Cut them like all other lines** is for values such as the colour `#1F77B4`. Until now, a table that starts each line with such a colour gave an empty green dataset.

***These two choices differ when the output doesn't start with column 1:*** `c2` of `#1F77B4⇥blue` gives `#blue` with the choice for column names, and `blue` with the other.

***Lines that start with `#` are still left out unless the user chooses otherwise.*** That has been deliberate since 2011, and [at least one published workflow](https://github.com/galaxyproject/iwc/blob/c07557fb/workflows/microbiome/metagenomic-genes-catalogue/metagenomic-genes-catalogue.ga) relies on it.

***This is only about Galaxy's own Cut (`Cut1`),*** not Advanced Cut from the Tool Shed or other tools that leave such lines out.

<details><summary>Details</summary>

- **With the choice for column names, comments that contain the delimiter are cut too,** for example the `##INFO` lines of a VCF file with the delimiter Comma. The help says so.
- **The message goes to stdout.** `Cut1` has no `profile`, so text on stderr would fail the job.
- **The version is now 1.0.3.** It is listed as a safe update from 1.0.1, so workflows saved with an older version run without a warning and get the default. This was checked with a workflow saved with 1.0.2.
- **The help also warns about quoted text.** Cut splits it wherever it contains the delimiter, so `"actin, beta"` becomes two columns with Comma. The help now says to convert such a CSV file to tabular first. Cut itself works as before here.

</details>

## Risks

A new setting in a tool can't easily be taken back once workflows use it (a one-way door).

<details><summary>Risk Details</summary>

- **Saved workflows will contain the setting** `hash_lines` and its values `discard`, `header` and `data`. Changing these later would break them.
- **Output changes for files without a final line break,** as described above. Nothing tells users about it. Uploads normally get one, so this mostly concerns the output of other tools.
- **Cut jobs run again once** where Galaxy would have reused an old one, because the version is different.
- **On an older Galaxy,** a workflow that uses the setting leaves the lines out again, if it runs with Cut 1.0.2.

</details>

<details><summary>Risk Review Advice</summary>

Please look at the three choices and their wording first. The third is the least needed, but without it, a table of colours would get a `#` in the wrong column. If you don't want the setting, its commit, the last one, can be dropped. Two parts of that commit should stay for the bug fix: the new version number, and the entry in the list of safe updates.

Please also consider whether the last character may change without a setting. It was data that got lost, so this PR treats it as a bug.

</details>

## Context

Picks up the idea of 🔀 #1190, which proposed three ways to handle such lines and was closed unfinished. Its choice to keep them uncut isn't offered here, because the column names would no longer fit the columns. Alternative kept on 🌿[cut_reports_skipped_lines_alt_original_scope](https://github.com/jmchilton/galaxy/tree/cut_reports_skipped_lines_alt_original_scope) - only the message and the help, without the setting and the bug fix. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>The scope stays as it is, after one expansion.</summary>

The first version had only the message and the help. It told users that their column names were gone, but not how to keep them, so the setting was added. Left out: reading quoted CSV, a `profile` for Cut, and the same message for Merge Columns. The report also shows how to split the branch into three PRs.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/cut_reports_skipped_lines/scope_evaluation/). Run via Opus at high effort.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>No bug found. The script now decides about <code>#</code> in one place.</summary>

It also led to a corrected docstring in `version_updates.py`. With the default setting, the old and the new script gave the same output in 3,060 runs on random files, apart from the last line of files without a final line break.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/cut_reports_skipped_lines/thermo_nuclear_review/). Run via Opus at high effort.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>No test was changed. Each new check fails without its part of the change.</summary>

There is a tool test for each choice of the setting. The last character needs an API test, because the upload of a tool test adds the missing line break.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/cut_reports_skipped_lines/test_challenges_debrief/). Run via Opus at medium effort.

</details>

### ✅ Second Frontier Model Review

<details><summary>Two findings for rare input. Neither led to a change.</summary>

- A line of column names in which only the first column has a name (`#name⇥`) counts as a comment and is kept whole.
- A tab inside quoted text becomes an extra column when Galaxy converts a CSV file to tabular.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/cut_reports_skipped_lines/codex_review/). Run via gpt-6.2-sol at high effort.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>The loop of the script was simplified in a commit of its own, before the change.</summary>

The loop over the columns is one `map` now. A commented-out older loop and an unused variable are gone.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/cut_reports_skipped_lines/baseline_refactor/). Run via Opus at high effort.

</details>

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All nine items pass, three of them from the checklist for workflows.</summary>

- [x] What does the user see when it fails? A red dataset with the script's message, as before. Skipped lines aren't a failure, and now show as a message on the output.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, they run the tool and check its output and message.
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, the first commit tests that lines starting with `#` are left out. The test for the last character comes with its fix.
- [x] Are the comments free of excess archeology? Yes, and a commented-out old loop is gone.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
- [x] Which existing workflows change behavior (if any)? Only those that cut the last column of a file without a final line break: the last character is no longer lost.
- [x] Who hits this in practice and what is the evidence? Anyone who cuts a table with its column names on a `#` line, such as VCF or ABRicate output. It was found in a real job whose column names were missing.
- [x] Were simpler or existing approaches considered? Yes: only a message, only two choices, or keeping the lines by default.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/cut_reports_skipped_lines/pr_checklist/). Run via Opus at medium effort.

</details>

## How to test the changes?

- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).

<details><summary>What the tests cover</summary>

- **Three tool tests,** one for each choice, on a VCF file. The first also checks the message.
- **An API test** for the last character of a file without a final line break.

</details>

- [x] Instructions for manual testing are as follows:

<details><summary>Manual testing</summary>

1. Paste this as a `tabular` dataset, with tabs between the columns:

   ```
   #KEY	a	b
   G1	1	2
   G2	3	4
   ```

2. Run **Cut** with `c1,c3`. Expand the output: it has two lines, and the message `Skipped 1 line(s) starting with #`.
3. Run it again on the same table, and choose **Cut them, and keep the # at the start of the line** under **Lines that start with #**. The output starts with `#KEY⇥b`.

</details>

## License

- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
