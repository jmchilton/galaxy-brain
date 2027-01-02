# Scope evaluation

**Recommendation: a modest expansion, scope 4.** Add a setting for lines that start with `#`, with today's behaviour as the default. Replace `chop` by `chomp`. Go to version 1.0.3 and list `Cut1` as a safe update for workflows. Leave commas inside quotation marks at the sentence in the help.

Run via Opus at high effort.

The message tells users that their column names are gone, but doesn't give them back. `chop` is in the same loop and silently changes data. One new version can carry both.

The branch has fewer than 100 lines, so there is no section on splitting it.

## What to implement

**The setting**, in `cutWrapper.xml` after `delimiter`:

```xml
<param name="hash_lines" type="select" label="Lines that start with #" help="Many tables have their column names on such a line.">
  <option value="discard" selected="true">Leave them out</option>
  <option value="header">Cut them, and keep the # at the start of the line (for column names)</option>
  <option value="data">Cut them like all other lines (for values that start with #)</option>
</param>
```

| `c2,c1` of | Leave out | `header` | `data` |
|---|---|---|---|
| `#CHROM⇥POS` | (nothing) | `#POS⇥CHROM` | `POS⇥#CHROM` |
| `#1F77B4⇥blue` | (nothing) | `#blue⇥1F77B4` (wrong choice here) | `blue⇥#1F77B4` |
| `##fileformat=VCFv4.1` | (nothing) | `##fileformat=VCFv4.1` | `.⇥##fileformat=VCFv4.1` |

Rules for `header`:

- All `#` at the start of the line, and any spaces after them, are taken off before the split and put back in front of the result.
- A line with only one column is written unchanged. Otherwise `c2` of a `##fileformat` line would give `##.`.

**The script** takes the value as a fifth argument (`'${hash_lines}'`, and `@ARGV == 5`). The message stays as it is, and appears only for `discard`.

**`chomp($line)`** instead of `chop($line)`.

**The version** is 1.0.3, with this line in `WORKFLOW_SAFE_TOOL_VERSION_UPDATES` (`lib/galaxy/tool_util/version_updates.py`):

```python
"Cut1": safe_update(parse_version("1.0.2"), parse_version("1.0.3")),
```

**The help** line about `#` becomes:

> - Lines that start with **#** are left out, even if they hold the column names, unless you choose otherwise under **Lines that start with #**. To see how many lines were left out, expand the output dataset in the history
> - If you keep them for the column names, lines with a single column, such as `##fileformat=VCFv4.1`, are kept unchanged

The line about quotation marks stays.

**Tests:**

1. The three tool tests of the branch stay as they are. They don't name the setting, so they test the default.
2. New tool test, `test.vcf`, `c2,c4`, `header`: 34 lines, among them `#POS⇥REF`, `##fileformat=VCFv4.1` and `500⇥C`. Stdout doesn't contain `Skipped`.
3. New tool test, `test.vcf`, `c2,c1`, `data`: 34 lines, among them `POS⇥#CHROM` and `500⇥chr1`.
4. New API test in `lib/galaxy_test/api/test_tools.py`, next to `test_map_over_with_complex_output_actions`. It uploads `a⇥1\nb⇥500` as `tabular` with `to_posix_lines=False`, cuts `c2`, and expects `1\n500\n`. Today it gives `1\n50\n`. A tool test can't show this, because its upload adds the final line break.

No new test data is needed.

<details><summary>The loop, as tried on small files</summary>

```perl
while (my $line=<IN>) {
   my $prefix = "";
   if ($line =~ /^#/ && $hash_lines eq "discard") {
     $skipped_lines++;
     next;
   }
   chomp($line);
   if ($hash_lines eq "header" && $line =~ s/^(#+ *)//) {
     $prefix = $1;
   }
   @in = split(/$del/, $line);
   if ($prefix && @in < 2) {
     print OUT "$prefix$line\n";
     next;
   }
   # the loop over @columns, as today
   print OUT $prefix, join("\t",@out), "\n";
   @out = ();
}
```

A script with the same logic gave the results in the table. With `discard` its output was the same as that of the branch with only `chomp` changed, on 13 files (columns `c1-c3`, delimiter Tab). Nothing was run in Galaxy.

</details>

**Also to change:** the [proposal](../../../../../issues_incubator/incubating/cut_drops_hash_lines/proposal.md), which now calls the setting a later step and doesn't mention `chop`, and the title of the branch.

**Follow-ups, not here:** Merge Columns leaves out the same lines without a message. Convert and Change Case split quoted text.

## The two decisions behind it

### Version

- **Why 1.0.3.** A workflow that uses the setting must not look the same as one for a Cut without it. On an older server, 1.0.2 would ignore the setting without a word.
- **Why the safe list.** A workflow saved with 1.0.2 then runs with 1.0.3, gets the default for the setting, and shows no warning (read in the code, not run). All 116 Cut steps in IWC are on 1.0.2.
- **What earlier changes did.** #14895 took a new version and the safe list, at a maintainer's request. In #21648 a reviewer asked for either a copy of the old version or no new version. That change had no new setting. Select (`Grep1`) got its setting "Keep header line" with a new version, and the safe list covers it.
- **Why no copy of 1.0.2.** The default gives the same output, and a copy would keep the `chop` error for old workflows.

### `chomp` has no default to fall back on

For every line that ends in a line break, both give the same result, also with Windows line ends. Only the last line of a file without a final line break changes:

| Last line, no line break | `chop` | `chomp` |
|---|---|---|
| `1⇥500`, `c2` | `50` | `500` |
| `1⇥5`, `c2` | `.` | `5` |

Who could depend on the lost character? Someone whose file ends in one stray character, such as a lone carriage return, or a test that compares with the wrong value. I know of no case. The lost character is data, and there is no message.

It is not common: uploads in the browser add the line break again since #24333. Uploads through the API don't by default, and a tool's output may lack it too.

## Scopes considered

### 1. As implemented

Counts the skipped lines, prints the number, and adds two sentences to the help. Output and version stay the same.

| Pros | Cons |
|---|---|
| <ul><li>No risk for existing workflows</li><li>Reaches people who run old workflows</li><li>Very quick to review</li></ul> | <ul><li>Users still can't get their column names with Cut</li><li>Leaves a known data error in the same loop</li></ul> |

### 2. A setting for lines that start with `#`

Scope 1, plus the setting above. #1190 had "Discard", "Keep as-is" and "Treat as column headings".

| Pros | Cons |
|---|---|
| <ul><li>Solves the problem and not only its silence</li><li>The default keeps today's output</li><li>Nobody objected to the choices in #1190, and its author still called them useful later. It lacked tests</li><li>Select, Select first and Select last got a setting for headers too</li></ul> | <ul><li>One more question in the form of a tool that is used a lot</li><li>Needs a new version</li><li>On an older server, a workflow that uses it loses the lines again</li><li>Advanced Cut from the Tool Shed already keeps them</li></ul> |

<details><summary>Why not exactly the choices of #1190</summary>

- **"Keep as-is" is left out.** It writes the whole `#CHROM` line above fewer columns, so the names no longer fit. It is useful for `##` lines, and `header` keeps those unchanged anyway.
- **"Treat as column headings" is changed a little.** In #1190 it turned `##` into `#`, so a comment looked like column names.
- **`data` is new.** The issue also names a list of hex colours. Moving the `#` would damage it when `c1` isn't the first column chosen.
- **The other parts of #1190**, steps in column ranges and another character for missing columns, have nothing to do with this issue.

If reviewers want only one new choice, keep `header` and drop `data`.

</details>

### 3. `chomp` instead of `chop`

Scope 1, plus the one-word fix and its test.

| Pros | Cons |
|---|---|
| <ul><li>Stops silent wrong numbers</li><li>One word, in the loop the branch already changes</li></ul> | <ul><li>Changes output without a choice, for files without a final line break</li><li>Not part of the issue</li><li>The column names are still lost</li></ul> |

On its own it would keep 1.0.2, as a plain bug fix.

### 4. Setting and `chomp` together (recommended)

Scopes 2 and 3, as described at the top.

| Pros | Cons |
|---|---|
| <ul><li>One new version and one review for everything in this loop</li><li>The new version also marks the change made by `chomp`</li><li>Still small: about 60 more lines, most of them tests</li></ul> | <ul><li>Two topics in one PR, so each needs its own commit and a sentence in the description</li><li>Talk about the setting could hold up the message and `chomp`</li></ul> |

If that happens, the setting can be taken out again and scope 3 remains.

### 5. Commas inside quotation marks

Scope 4, plus splitting only at commas outside quotation marks.

| Pros | Cons |
|---|---|
| <ul><li>Stops columns from shifting in CSV files with quoted text</li></ul> | <ul><li>Changes output, or needs a second setting</li><li>Needs rules for a lone quotation mark (`5" pipe`), doubled ones, and whether to keep them in the output</li><li>Galaxy's conversion from `csv` to `tabular` already does it</li><li>Rare: 1 of the 116 steps in IWC uses Comma</li></ul> |

Not recommended. Cut splits at a character and never claimed to read CSV. The sentence in the help is enough.
