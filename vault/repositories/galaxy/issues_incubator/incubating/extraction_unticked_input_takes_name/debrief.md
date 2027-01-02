# Debrief: an input that isn't ticked takes the name

## Result

The finding is right, and a bit wider than written: the other input needn't be deleted or a failed download. Checked on 2027-01-02 with [`reproduce.test.ts`](reproduce.test.ts), a Vitest test of the form, on `dev` (`a6a05e651e6`) and with the form of `release_26.2` (`11dcd0b704f`). No Galaxy server was used.

| Question | Result |
| --- | --- |
| Extracting from the history, without a notebook | ✅ the same. The form sends `Table (2)` to the server |
| Renaming the good input to `Table` | ✅ stays `Table (2)`. From the code: the message still says "Input renamed" |
| Name in the finished workflow | The form sends `Table (2)`, and the server uses the names it gets (read in `extract_steps_by_ids`) |
| Good file first, deleted one second | No problem: the first in the list gets the plain name. Run once, not in the kept test |
| Notebook, and the other input is just not used | ✅ the same, with nothing deleted |
| The user unticks the first of two inputs, and renames the second | ✅ stays `Table (2)` |
| 26.1 | ❌ not affected. It adds no numbers. Run with an adapted copy of the test, which wasn't kept |

**Oldest release:** 26.2, which isn't released yet. The numbers came with #22853 (`063fb67738b`).

## Recommendation: too small for its own issue

Worth fixing before 26.2.0, because it is new there and the rename does nothing. But the result of the workflow is right, only a name is off, and the editor that opens after the extraction should let the user change it (not tried). The fix is about 15 lines in one file, so a PR says as much as an issue would.

## Choices for the implementer

1. **Where:** a small branch on `release_26.2`, or a commit on [`extract_next_followups`](../../../branches/active/extract_next_followups/index.md) (#24225, a draft). That one changes the same form for the same release and doesn't fix this. Two of the four hunks of the [sketch](sketch.patch) don't apply there, so a separate branch means a small conflict for whichever comes second.
2. **Ticking an input whose name is taken:** the sketch gives the number to the input just ticked. That renames nothing else. The other way, to always number from the top of the list, would change an input the user didn't touch.

[`sketch.patch`](sketch.patch) is for `dev`. With it, all of `reproduce.test.ts` and the 48 existing tests of the form pass. It wasn't tried in a browser.

## Duplicates and overlap

None. Searched issues and PRs, open and closed, for workflow extraction, input names, labels, deleted datasets and the form's name, and the galaxy-brain records.

**Finding 9** (two files from one upload request block the extraction) is a different problem in the same form: one box holds both files, so one name is sent twice. #24225 seems to cover it: it gives each original dataset a box of its own (`_summary_rows`). Read, not run.

## Review

A fresh subagent checked the proposal against the code and both PRs, and ran the test with and without the sketch. It found no duplicate and no hole: 40 random runs of ticking and renaming never gave two ticked inputs the same name. It corrected that only an input **higher in the list** takes the name when the form opens, and added to the steps to wait for the first dataset before deleting it.

Not tried by anyone: the steps in a browser with a server, up to the name in the saved workflow.
