# Debrief: Cut, lines with # and quoted commas

> **Update, later on 2027-01-02:** the proposal now includes the setting and the lost last character (choices 1 and 5 below). The [branch](../../../branches/active/cut_reports_skipped_lines/index.md) has both. Its evaluation showed that the message alone doesn't bring the column names back. The rest of this debrief describes the first version of the proposal, and the choices as they were open then.

## Result

Both findings are right. Checked on 2027-01-02 with [`reproduce.sh`](reproduce.sh), which runs the tool's script from `dev` at `a6a05e651e6` without a server. `cutWrapper.pl` and `cutWrapper.xml` are the same files in 25.1, 26.0, 26.1, 26.2 and `dev`. The job in Galaxy is from the finding, on 26.2.rc1.

| | 33: lines with `#` | 37: quoted commas |
| --- | --- | --- |
| Seen | The lines are missing, no output on stdout or stderr | `c4` gives 500 (the length) for G1 and 5 (right) for G2, no message |
| Intended? | Yes, since 2011 | Never considered: the tool splits at a character |
| In the help or a test? | No | No. The help shows an example with commas, without quotation marks |
| Recommendation | **File** | **Too small** for its own issue |
| Smallest useful fix (see the update above) | Number of skipped lines on stdout, and a sentence in the help | A sentence in the help |

Everything is in `galaxyproject/galaxy` (`tools/filters/`). **Advanced Cut** (bgruening) and **Column join** (tools-iuc) live elsewhere and need no change.

## 33: who depends on it

- **Intended.** d2d69561086 (June 2011) is "Patch from Peter Cock (bug534) for cut tool to ignore commented lines". The [galaxy-dev list](https://lists.galaxyproject.org/archives/list/galaxy-dev@lists.galaxyproject.org/thread/XLDOYY6FTV2PYRZUA3PKYMFUMXHPQQ6J) gives the title of that report as "Cut column tool messes up # header lines". The report itself is gone, so we don't know whether losing the header was meant.
- **Used a lot.** 36 of the 133 IWC workflows have 116 **Cut** steps, all on version 1.0.2.
- **At least one workflow needs it.** IWC's metagenomic-genes-catalogue cuts a column from three reports and runs **Remove beginning** on two of them. The third, from ABRicate, has its header in a `#FILE` line, which **Cut** has already dropped. Keeping such lines by default would put that header among the contig names (read, not run).
- **An earlier attempt.** #1190 (blankenberg, 2015) added the choices "Discard" (the default), "Keep as-is" and "Treat as column headings". Nobody objected to them. It waited for tests, and was closed in October 2024 in a cleanup.

## 37: why it is too small

- **The tool never promised CSV.** It splits at one of seven characters, like `cut` on the command line. Galaxy's own "Convert CSV to tabular" reads quotation marks, and gives 12 and 5.
- **Rare.** One of the 116 steps in IWC uses **Comma**, on a file without quotation marks.
- **The harm is real**, though: wrong numbers with no message. That is why the sentence in the help is worth adding, where the help now shows commas: quotation marks are ignored, so convert a CSV file to tabular first.

The finding's first suggestion, to accept only tabular files, doesn't work. **Cut** takes `txt`, and the other delimiters need that: a `txt` file has no converter, so it could no longer be chosen.

Splitting only at commas outside quotation marks is possible. It would change just the lines that have a comma inside them, which come out wrong today. But a lone quotation mark, as in `5" pipe`, needs a rule, and it changes output. It fits `dev` with a new version, if John wants it.

## One issue, one branch

The causes are separate: a deliberate skip, and a split that knows no quotation marks. So the issue leaves out 37. The sentence for 37 goes into the same help text, so it can come with the same branch, which should mention it in its description.

## Other tools with the same behaviour

Not in the issue, as each needs its own decision.

| Tool | Lines with `#` | Quoted commas |
| --- | --- | --- |
| **Filter** (`Filter1`) | Left out, number reported | Tabular only |
| **Sort** (`sort1`) | Kept at the top, said in the form | Tabular only |
| **Group** (`Grouping1`) | The user chooses | Tabular only |
| **Summary Statistics** | Left out, said in the help | Tabular only |
| **Merge Columns** (`mergeCols1`) | Left out **without a message**, as in Cut (run) | Tabular only |
| **Convert** (`Convert characters1`) | Kept | Split, as in Cut (run) |
| **Change Case** | Kept | Split, as in Cut (read) |

**Merge Columns** has exactly the problem of 33. It could follow once the wording for **Cut** is settled.

## How earlier changes to such tools were handled

- **New output or parameter:** new version. `Grep1` changed the values of a parameter without keeping the old version, which inverted a published workflow (#12249). The old version came back in #12252.
- **Same output:** mixed. #14895 (**Select first**) got a new version and an entry in `WORKFLOW_SAFE_TOOL_VERSION_UPDATES`, at a maintainer's request. #21648 (`Grep1`) went back to the old version number before the merge.

## Choices for the implementer

1. **Message only, or a setting too?** First proposed: the message and the help. Now: the setting too. It is what users need who want the header, and #1190 has a design for it.
2. **Version.** Now 1.0.3, because of the setting. With a message and help only, keep 1.0.2, as the output is the same. With a setting, go to 1.0.3 and add `Cut1` to the safe updates.
3. **Base.** `dev`. It is an improvement, not a regression. A message and help text change no output, so `release_26.2`, which isn't released yet, would also be possible. A setting or any change of output belongs on `dev`. 25.1 to 26.1 still take fixes, but this isn't urgent enough.
4. **stdout, not stderr.** The tool has no `profile`, so anything on stderr turns the job red.
5. **`chop`.** The same loop removes the last character of a file that has no line break at its end. Checked: `c3` of a last line that ends in `cd` comes out as `c`. The debrief of [#24311](../../../issues/closed/24311/debrief.md) noted it. `chomp` fixes it. Now part of the issue and of the branch.

## Duplicates and overlap

None. Searched issues and PRs, open and closed, for Cut, `cutWrapper`, comments, headers, CSV, quotation marks and delimiters, and the galaxy-brain records. #3713 is about the linting of **Advanced Cut**, which has a file of its own.

## Review

A fresh subagent checked the proposal against the code, #1190, the 2011 commit, the sources of ABRicate and **Column join**, and the IWC workflow. It ran `reproduce.sh`, and found no duplicate and no wrong premise. It corrected what the workflow does with the three columns, and narrowed "workflows rely on it" to the one workflow we can show. It made the case for a setting fairer: with today's behaviour as its default, a setting changes no existing workflow. It added **Advanced Cut** as a way round (from its source, not run in Galaxy).

The setting and the last character were added to the proposal after this review. The example for the last character was run with the script from `dev`.

The message was later seen in a browser, on a server running the branch: the expanded output dataset shows it (see the [pictures](../../../branches/active/cut_reports_skipped_lines/screenshot_debrief.md)).
