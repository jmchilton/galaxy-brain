# Implementation debrief

**READY.** The **Cut** tool (`Cut1`) now says how many lines starting with `#` it left out, and has a setting to keep them. It also no longer loses the last character of a file without a final line break.

Head `a65a59f3dad`, five commits on `dev` at `a6a05e651e6`, 88 lines added and 33 removed, 56 of the added lines are tests.

## Questions for John

The coordinator decided the first three, not John. The others come from the expansion.

1. **Is `dev` the right base?** Recommended: yes. It is an improvement with a new setting, not a regression.
2. **Is version 1.0.3 right?** The plan was to keep 1.0.2 for a message and help only. With a new setting, a new version is recommended, so that a workflow that uses the setting can't run without it unnoticed. `Cut1` is listed as a safe update from 1.0.1, so old workflows run without a warning. #14895 did the same. No copy of 1.0.2 is kept.
3. **Should the setting be in this PR?** The plan was to start without it. The scope evaluation recommended it, because the message alone doesn't bring the column names back. It is the last commit, so it can be dropped.
4. **Is it right to change the output for files without a final line break?** This is the only change that existing workflows get without asking. A last line `1⇥500` cut to `c2` gives `500` now and gave `50` before. Recommended: yes. The lost character was data, there was no message, and we know of nobody who could depend on it.
5. **Are three choices right?** "Cut them like all other lines" is for values such as `#1F77B4`. It is rarely needed, and the closest call of the second scope evaluation.

## What changed

| Where | Change |
| --- | --- |
| `cutWrapper.pl` | Prints `Skipped 4 line(s) starting with #` on stdout, only if there are any. Text on stderr would turn the job red |
| | `chomp` instead of `chop` |
| | A simpler loop, in its own commit, with the same output |
| `cutWrapper.xml` | The setting "Lines that start with #": leave them out (default), cut them and keep the `#` at the start of the line, or cut them like all other lines |
| | The help names the skipped lines and the setting. It also says that quoted text is split where it contains the delimiter, and that a CSV file should be converted to tabular first |
| `version_updates.py` | The safe update for `Cut1`. The comment at the top now allows new settings with a default |

This covers both findings of the [prepared issue](../../../issues_incubator/incubating/cut_drops_hash_lines/index.md): 33, the lines with `#`, and 37, the quoted commas, which has no issue of its own. For 37 there is only the help text.

## Process

- **One scope expansion** of two, see the [rescope debrief](implementation_rescope_debrief.md). The [second evaluation](scope_evaluation.md) keeps the scope. The original is an [alt branch](alts/original_scope.md).
- **Hardening ran twice:** tests, Codex, baseline refactoring and scope. The strict code quality review ran only after the expansion, as the first version had about 25 lines. The first round is in `earlier_drafts/1/`.
- **Not run, because they don't apply:** browser tests, performance and screenshots. The branch changes no client code, query or endpoint.
- **Codex ran nothing,** because its sandbox doesn't start on this machine. It reviewed the diff and the files as text.

## Checks

- **Tool tests of Cut:** all 5 pass, 3 of them new.
- **API tests:** the new one for the last character passes, and so does the older one that uses Cut.
- **Old against new script,** with the default: the same output on 9 files with all seven delimiters, and in 3,060 runs on random files in the code review, apart from the last character.
- **Formatting and types:** clean. `mypy` on the two changed Python files finds nothing in them, only one error in `galaxy/managers/notification.py`, which the branch doesn't touch.
- **CI on the fork:** the tool tests that include Cut, the framework, unit and Tool Shed tests and linting pass. `test_images.py::test_unparsable_metadata` fails in "Test Galaxy packages", which installs the newest versions of Python packages. `tifffile` 2027.1.1 came out the day before, and is the likely reason. The branch doesn't touch images.

The message and the setting weren't looked at in the browser.

## Known limits

- **Comments that contain the delimiter** are cut when the `#` is kept, for example `##INFO` lines with "Comma" or any sentence with "Whitespace". The help says so.
- **A line of column names in which only the first has a name** (`#name⇥`) counts as a comment and isn't cut.
- **A tab inside quoted text** becomes an extra column when a CSV file is converted to tabular.
- **On an older Galaxy,** a workflow that uses the setting leaves the lines out again.

## Possible follow-ups

- **Merge Columns** leaves out the same lines without a message.
- **Convert** and **Change Case** split quoted text.
- **A `profile`** for Cut, so that text on stderr no longer fails the job.
- **The [proposal](../../../issues_incubator/incubating/cut_drops_hash_lines/proposal.md)** still says that the setting can follow separately, and doesn't mention the last character. It needs an update before it is filed.

## Snapshot

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/cut_reports_skipped_lines/differential-review/snapshots/20270102T134402Z-hardening-a65a59f3dadf.json
  hardening @ a65a59f3dadf vs origin/dev (merge-base a6a05e651e65)
  since 20270102T133200Z-implementation-72e62662d0ef:
    commits: 1 same, 0 rebased, 4 changed, 0 new, 0 dropped
    hunks:   7 carried, 1 changed, 2 new, 2 dropped
    changed b740e89a23e3 Simplify the loop of the Cut script (2 differing hunks)
    changed 39c0e8af36ca Cut reports how many lines starting with # it skipped (0 differing hunks)
    changed 1ad036dcb33b Keep the last character when Cut reads a file without a final newline (0 differing hunks)
    changed a65a59f3dadf Add a setting to Cut for lines that start with # (2 differing hunks)
```
