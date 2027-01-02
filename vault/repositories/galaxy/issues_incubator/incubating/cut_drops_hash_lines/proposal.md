**Title:** Cut loses lines that start with #, and sometimes the last character, without saying so

The Cut tool (`Cut1`) drops every line that starts with `#`, often the line with the column names, and neither its help nor the job says so.

It also loses the last character of a file that has no line break at its end. Cut with columns `c1,c3`:

| | Input | Output today | What is lost |
|---|---|---|---|
| **Lines with `#`** | `#KEY⇥a⇥b`<br>`G1⇥1⇥2`<br>`G2⇥3⇥4` | `G1⇥2`<br>`G2⇥4` | the column names |
| **No line break at the end** | `G1⇥1⇥200`<br>`G2⇥3⇥400` | `G1⇥200`<br>`G2⇥40` | a digit: 40 instead of 400 |

In both cases, the job is green and has no message. The first is intended, but hard to notice. The second is a bug.

## Lines that start with #

If the next tool expects a header, it takes the `G1` line for the column names, and the first row of data is lost too.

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
4. No setting of the tool keeps the line.

`tools/filters/cutWrapper.pl` skips the lines at `if ($line =~ /^#/)`. The script is the same in 25.1 and `dev`.

</details>

## The last character

The script removes the last character of every line, as it expects a line break there. If the file ends without one, that is the last character of the data, in the last column. It is only noticed if somebody compares the values, as `40` looks as good as `400`.

Uploads normally get a final line break, so this mostly concerns files written by other tools.

<details><summary>To reproduce</summary>

Without a server, in a clone of Galaxy:

```sh
printf 'G1\t1\t200\nG2\t3\t400' > table.tsv
perl tools/filters/cutWrapper.pl table.tsv c1,c3 T out.tsv
cat out.tsv
```

The last line is `G2⇥40`. The cause is `chop($line)` in `tools/filters/cutWrapper.pl`. In Galaxy, upload the file through the API with `to_posix_lines` set to `false`, so that it doesn't get a line break.

</details>

## Context

Related to 🔀 #1190, which would have let users choose what happens to lines with `#`. It was closed unfinished. Skipping them has been deliberate since 2011 (d2d69561086), and at least one published workflow relies on it (see the alternatives), so this issue doesn't ask to change the default.

## Proposed Approach

Say in the help that lines starting with `#` are left out, and print the number of skipped lines, as Filter does. Galaxy then shows it with the output dataset. Add a setting that keeps these lines, with today's behaviour as the default. Keep the last character of a file without a final line break.

Existing workflows would give the same output, except for the last value of files without a final line break.

<details><summary>Details</summary>

- **The message must go to stdout.** `Cut1` has no `profile`, so Galaxy treats anything on stderr as a failed job. Print it only if lines were skipped.
- **The setting needs three choices:** leave the lines out (the default), cut them and keep the `#` at the start of the line (for column names), or cut them like all other lines (for values such as hex colours).
- **For the last character,** `chomp` instead of `chop` removes only a line break.
- **The tool gets a new version.** With `Cut1` in `WORKFLOW_SAFE_TOOL_VERSION_UPDATES`, existing workflows don't warn about it.
- **Tests:** a tool test for each choice, one of them with the message. Neither of today's two tests has a line with `#`. The last character needs an API test, because the upload of a tool test adds the line break.

</details>

## Alternative Approaches

The message alone would be a smaller change, but it doesn't bring the column names back. Keeping the lines by default would change the results of existing workflows. Until something changes, Advanced Cut from the Tool Shed keeps them.

<details><summary>Alternatives In Detail</summary>

### Alternative: Only the message and the help

<details><summary>Description</summary>

#### Details

Report the number of skipped lines and mention them in the help, without a setting. The output and the form stay the same.

#### Why the proposed approach is preferred

Users would learn that their column names are gone, but not get them back. They would need another tool, or have to add the names again by hand. If a setting isn't wanted, the message is still worth having.

</details>

### Alternative: Keep the lines by default

<details><summary>Description</summary>

#### Details

Treat lines that start with `#` like all others.

#### Why the proposed approach is preferred

It changes results. For example, IWC's [metagenomic-genes-catalogue](https://github.com/galaxyproject/iwc/blob/c07557fb/workflows/microbiome/metagenomic-genes-catalogue/metagenomic-genes-catalogue.ga) cuts the contig column from three reports and concatenates the results. It runs **Remove beginning** on the two whose header has no `#`, and not on the ABRicate report, because Cut has already dropped its `#FILE` line.

</details>

### Alternative: A setting for the last character too

<details><summary>Description</summary>

#### Details

Keep losing the last character unless the user chooses otherwise, so that no existing workflow gives other output.

#### Why the proposed approach is preferred

The lost character is data, and nobody would choose to lose it.

</details>

</details>
