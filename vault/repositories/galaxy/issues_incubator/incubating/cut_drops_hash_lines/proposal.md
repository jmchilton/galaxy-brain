**Title:** Cut leaves out lines that start with # without saying so

The Cut tool (`Cut1`) drops every line that starts with `#`, often the line with the column names, and neither its help nor the job says so.

Cut with columns `c1,c3`:

| Input | Output today |
|---|---|
| `#KEY⇥a⇥b`<br>`G1⇥1⇥2`<br>`G2⇥3⇥4` | `G1⇥2`<br>`G2⇥4` |

The job is green and has no message. If the next tool expects a header, it takes the `G1` line for the column names, and the first row of data is lost too.

Many tables have their column names on such a line: VCF files have `#CHROM`, ABRicate writes `#FILE`, and Column join writes `#KEY` by default. A table in which every line starts with `#`, such as a list of hex colours, gives an empty green dataset.

Some other tools that ship with Galaxy do tell the user. Filter reports `Skipped 1 comment (starting with #) or blank line(s)`, and the form of Sort says "# characters are already considered as comments and kept".

<details><summary>To reproduce</summary>

1. Paste this as a `tabular` dataset, with tabs between the columns:

   ```
   #KEY	a	b
   G1	1	2
   G2	3	4
   ```
2. Run **Cut** with `c1,c3`, delimited by **Tab**.
3. The output has two lines. The dataset has no message, and the job's stdout and stderr are empty.

`tools/filters/cutWrapper.pl` skips the lines at `if ($line =~ /^#/)`. The script is the same in 25.1 and `dev`.

</details>

## Context

Related to 🔀 #1190, which would have let users choose what happens to these lines. It was closed unfinished. Skipping them has been deliberate since 2011 (d2d69561086), and at least one published workflow relies on it (see the alternatives), so this issue doesn't ask to change the output.

## Proposed Approach

Say in the help that lines starting with `#` are left out, and print the number of skipped lines, as Filter does. Galaxy then shows it with the output dataset. The output stays the same.

<details><summary>Details</summary>

- The message must go to stdout. `Cut1` has no `profile`, so Galaxy treats anything on stderr as a failed job.
- Print it only if lines were skipped.
- If the tool version goes up, add `Cut1` to `WORKFLOW_SAFE_TOOL_VERSION_UPDATES`, so that existing workflows don't warn about a different version.
- Add a tool test with such lines that checks both the output and the message. Neither of today's two tests has one.

</details>

## Alternative Approaches

A setting that keeps these lines would help users who need the header. It can follow separately; until then, Advanced Cut from the Tool Shed keeps them. Keeping them by default would change the results of existing workflows.

<details><summary>Alternatives In Detail</summary>

### Alternative: Add a setting that keeps the lines

<details><summary>Description</summary>

#### Details

#1190 had three choices: leave the lines out (the default), keep them whole, or cut them like the others with the `#` put back in front. With the first as the default, existing workflows would give the same output.

#### Why the proposed approach is preferred

The message doesn't bring the header back, so the setting is still useful. But users need to know that lines are missing before they look for a setting, and the message also reaches people who run existing workflows. It is a smaller change, and a setting would need it too.

</details>

### Alternative: Keep the lines by default

<details><summary>Description</summary>

#### Details

Treat lines that start with `#` like all others.

#### Why the proposed approach is preferred

It changes results. For example, IWC's [metagenomic-genes-catalogue](https://github.com/galaxyproject/iwc/blob/c07557fb/workflows/microbiome/metagenomic-genes-catalogue/metagenomic-genes-catalogue.ga) cuts the contig column from three reports and concatenates the results. It runs **Remove beginning** on the two whose header has no `#`, and not on the ABRicate report, because Cut has already dropped its `#FILE` line.

</details>

</details>
