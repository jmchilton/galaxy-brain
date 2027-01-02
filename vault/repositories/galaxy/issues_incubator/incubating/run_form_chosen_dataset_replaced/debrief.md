# Debrief: the run form replaces the chosen dataset

## Result

The claims in [raw.md](raw.md) are right, now seen in a browser, and it's a regression in 26.1. Checked on 2027-01-02 with [reproduce_browser.py](reproduce_browser.py) ([results](results.json), [picture](before_after.png)). Each version ran with its own server, client and empty database.

| What | `dev` | 26.2 | 26.1 | 26.0 |
| --- | --- | --- | --- | --- |
| Older dataset chosen by search, then a job finishes | ❌ newest, and the run used it | ❌ same | ❌ same | ✅ kept |
| Landing request names an older dataset | ❌ newest | ❌ | ❌ | ✅ |
| Rerun of a run with an older dataset | ❌ newest, marked as changed | read | read | ✅ |
| Chosen on the first page, pushed off it by new datasets | ❌ newest | ❌ | read | |
| Chosen by scrolling; older list; older dataset in the expanded form | ❌ newest | read | read | |
| Optional input | ❌ "Nothing selected" | read | read | |
| Several datasets | ❌ the older ones are dropped | read | read | |
| Expanded form, dataset input of a tool step | ❌ goes back to the newest right after the choice | ❌ | read | |
| Chosen dataset deleted | ❌ newest | read | read | ❌ |
| Chosen dataset hidden, or its job fails | ❌ newest | read | read | |
| Chosen dataset converted by another job, run form | ❌ newest | read | ❌ | ❌ |
| The same in a tool form | ❌ newest | read | read | ❌ |
| Older dataset in a tool form | ✅ kept | read | read | |

"read": not run, but the code is the same.

- **Where it ran:** `dev` and the older releases in existing worktrees whose branches don't change the forms. 26.2 is the branch `run_form_repeated_datasets_26_2`, which changes only inputs that share a dataset. The test workflow has one input.
- **New compared to the claims:** optional inputs, several datasets, hidden and failed datasets, the tool step in the expanded form, and that no scrolling is needed: 50 newer datasets are enough.
- **Not as claimed:** tool forms keep an older *dataset*, since the server adds it. They lose older *collections* (#24219) and converted datasets.

## Since when

[#22643](https://github.com/galaxyproject/galaxy/pull/22643) brought the pages (merged 2026-05-22, first in 26.1.0). The form already reloaded on each history change before that ([#15565](https://github.com/galaxyproject/galaxy/pull/15565), 23.0), but with all options. [#23384](https://github.com/galaxyproject/galaxy/pull/23384) (26.1) repaired loading more pages in the run form. Nothing later handles the choice.

The deleted and converted cases are older: 26.0 has them too.

## Duplicates

None in Galaxy's issues and PRs, open and closed, or in the galaxy-brain records. Nearby:

- [#24219](https://github.com/galaxyproject/galaxy/issues/24219), with the branch [`issue_24219_pin_offpage_collections_26.1`](../../../branches/active/issue_24219_pin_offpage_collections_26.1/index.md) (no PR yet): older collections in tool forms. It changes only what the server answers to a request that contains the chosen values. The run form sends none, and the tool step in the expanded form ignores that part of the answer. So it solves none of this.
- [#11136](https://github.com/galaxyproject/galaxy/issues/11136) and [#24176](https://github.com/galaxyproject/galaxy/issues/24176): the expanded form ignores earlier choices when it opens. Another cause.
- [`run_form_repeated_datasets_26_2`](../../../branches/active/run_form_repeated_datasets_26_2/index.md): inputs that would share a dataset become empty instead of taking the newest one. By reading, an older choice in such an input is still lost.

**For #24219:** its text says the collection is lost at the next refresh. In the browser it is lost right after the choice, because choosing it already refreshes the form. An older collection can't be chosen in a tool form at all.

## If the chosen dataset is deleted

Show its name, say that it was deleted, and block the run. That is what the tool form does today: "Parameter 'input1': the previously selected dataset has been deleted.", and **Run Tool** is disabled. The run form must not pick another dataset. An optional input should say it too, not just become empty. A dataset whose job failed needs the same.

## Choices for the implementer

1. **Where to keep the choice?** The form looks up missing items by ID (proposed), the server adds them as for tool forms, or `FormData` remembers the picked option. Only the first two cover landing pages and reruns. The server way is more consistent, but changes the API.
2. **Deleted:** keep the name with a message (proposed), or empty the input with a message.
3. **Hidden while the form is open:** keep it (proposed).
4. **A dataset from another history,** in a landing request or rerun, or after switching histories with the form open: empty the input and say why (proposed). Not tried.
5. **Converted:** keep the original (proposed), or switch to the converted one. In tool forms this needs its own fix, and could be left out.
6. **Target:** 26.1 (proposed), the oldest release with the bug. `FormData.vue` and the tool step differ on `dev` (Vue 3), so the merge forward needs care.
7. **One branch or two?** Taking over `pinned` in the tool step is a few lines and could go first.

## For the implementer

- **Initial values from the server look like choices.** `get_initial_value` can name a collection that the input doesn't offer. Today the form replaces it with the first option. A lookup by ID would keep it. See scope 5 of the [scope evaluation](../../../branches/active/run_form_repeated_datasets_26_2/scope_evaluation.md).
- **`keepOptions` never forgets.** A dataset dragged into the input survives a reload, but also its own deletion: it stays selected with a tick.
- **During the lookup** the input must not emit the first option, or the choice is gone before the answer comes.
- **Files in common:** `fetch_import_failures_26_2` and `run_form_repeated_datasets_26_2` change the same lines of `FormData.vue`. Both add a reason not to take the first option. Open PRs that touch the run form: #25546, #25498, #25336, #24786, #23986.
- **Tests:** `test_workflow_run.py` has paging tests for both forms to build on. `limit` can't be set for the run form, so a browser test needs more than 50 datasets. A Vitest for `FormData` needs only a new list of options.

## Review

A fresh subagent checked the proposal against the results, the code of all four branches and the cited PRs and issues, and edited it. It found no duplicate. It added that the lookup must finish before the new options reach `FormData`, and the cases of a failed job and of another history. The failed job was then confirmed in a browser.

## Before filing

The picture, script and results are linked at their place on `main`. The filing script moves this record, which breaks the links. Pin them to a commit first.

## Not checked

The proposed fix hasn't been tried. Landing requests and reruns for collections weren't run.
