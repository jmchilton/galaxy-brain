# Debrief: values that a sample sheet's columns don't accept

## Result

Row K is **two issues and two branches**:

| | About | Record |
| --- | --- | --- |
| **K** | Galaxy refuses a value, but only after the downloads, and doesn't say which one or why | This one |
| **K2** | Galaxy accepts a cell that nobody filled in, and stores empty text, 0 or "no" | Not prepared, see [below](#k2-cells-that-nobody-filled-in) |

K changes no import that works today, if the early check is [limited](#what-the-early-check-must-leave-to-the-job). K2 changes what can be imported and what is stored, and needs John's decisions first.

## The five statements

Checked on 2027-01-02 in a browser with [reproduce_browser.py](reproduce_browser.py), on row J's branch at `d0228997050` (`release_26.2` at `11dcd0b704f` with J's change).

| # | Statement | Result | Goes to |
| --- | --- | --- | --- |
| 1 | The grid ignores validators | ✅ Right. It also takes wrong values from a table, whatever the rule | K |
| 2 | A required text column can stay empty, with a green tick | ✅ Right, for links only and for a pasted table. The server accepts the empty text too | K2 |
| 3 | A required number starts as 0 | ⚠️ **Only if the workflow file gives no default.** In a workflow made in the editor the cell is empty, and the import is refused | K2 |
| 4 | "Unknown error", the typed values are gone, the sheet stays `new` with a clock | ✅ Right, all of it | K |
| 5 | An optional yes or no cell left alone is stored as "no" | ✅ Right | K2 |

On 3: a new column in the editor is a text column. Changing its type to a number stores `null` as the default (seen in the browser, and in a unit test of `FormColumnDefinition.vue`). The editor then shows "0" when the workflow is opened again (read, not tried).

## What the form does today

Each column is required. "Refused" means "Unknown error", with the reason only in the job, unless the table says otherwise.

| Case | Sheet | Result |
| --- | --- | --- |
| Validators, wrong values typed | No mark, no message | Refused, values gone |
| Validator, wrong value in a pasted table | No mark | Refused |
| Validator that refuses empty text, left alone | Empty | Refused |
| Allowed values, another one in a pasted table | No mark | Refused |
| `two` for a whole number in a pasted table | "Invalid Number" | Refused |
| Allowed values, left alone | Empty | Refused |
| Identifier of another sample, left alone | Empty | Refused |
| Numbers of a workflow made in the editor, left alone | Empty | Refused. Only seen in the browser with the trial below. Without it, the case stopped before the import, and the result is from `test_api`, which sends `null` |
| Validator, sheet for an existing list | No mark | Refused at once with the reason, but without sample or column. Values gone |
| Text, number, yes or no, left alone, no default in the workflow file | Empty, 0, unticked | ⚠️ Imported as `""`, 0, `false` |
| Text, one cell of a pasted table empty | Empty | ⚠️ Imported as `""` |

[reproduce_server.py](reproduce_server.py) has what the server's check says for each kind of column.

## With row C's branch

`fetch_import_failures_26_2` (`e85cfeab9c8`) merges with J's branch without conflicts. On that merge, in the browser:

- **Fixed:** the typed values stay. The proposal's steps to reproduce were only run here and with the trial, not on J's branch alone.
- **Not fixed:** "Unknown error", the sheet that stays `new`, and the downloads for nothing.
- **Useful here:** it shows the reason if Galaxy refuses the request itself. On 26.2 and `dev`, `fetchDatasetsToResponse` ignores such an error.

## A trial of the proposed fix

About 30 lines on the merge of J and C, all on the server, in `_fetch_util.py` and `sample_sheet_util.py`. Nothing was changed in the client. In the browser, **Import** then failed at once:

```
Failed to create sample sheet collection for supplied input.
Batch of s2: Write the batch as batch_1.
Dose of s2: Value ('%s') must fulfill (1 <= value <= 10)
Note of s2: Must have length of at least 1 and at most 5
```

The typed values stayed, and the history had no sheet. With numbers left empty the message was "Replicate of s1: None was not an integer as expected", one line for each cell. So the branch should word a missing value better, and limit the list. The trial wasn't kept as a branch, and no existing tests were run with it.

### What the early check must leave to the job

The trial's check was compared with the real `data_fetch.py` and the collection builders, for 30 kinds of requests. They agree for rows per element, `rows` of the target, both at once, rows without an element, missing rows, pairs, and repeated names of single files. **The trial is too strict in these cases,** which are imported today:

| Request | Today | The trial |
| --- | --- | --- |
| Two pairs with the same name, the second without a row or with a wrong one | The first row counts, the second is never checked | Refused, as it takes the last one. If only the first is wrong, it misses that |
| `column_definitions` for another type, such as `list` | The rows are ignored | Refused |
| No elements, and a column definition that isn't valid | An empty sheet | Refused |

It rightly skips elements without a name and those from an archive or a folder. Some of these can be imported today, such as an archive with a folder for each pair.

The trial sits in `validate_and_normalize_targets`, which other requests use too. The check belongs in `create_fetch`, after that function.

## Overlap

Nothing covers this. Searched issues and PRs, open and closed, in `galaxyproject/galaxy`, and the galaxy-brain records. Current `dev` (`a6a05e651e6`) has the same code.

| Branch or PR | Overlap |
| --- | --- |
| `fetch_import_failures_26_2` (C) | **K needs it,** see above. It also names rows without a link before the import, the pattern for K2. It renames the selectors of the grid |
| `sample_sheet_empty_optional_cells_26_2` (J) | Same file on the server, `sample_sheet_util.py`. K2 needs its rule for empty cells. Without J, K would refuse empty optional cells of text tables sooner, but they are refused today too |
| `sample_sheet_unique_identifiers_25_1` (D2) | None in the behavior. It leaves open whether `POST /api/tools/fetch` should refuse repeated identifiers. That would fit in the same place as K's check, but it refuses requests that work today, so it is another decision |
| `sample_sheet_table_headers_26_2` (I) | None in K's files except a possible neighbor in the parser. More tables keep their values, so more wrong values reach the check |
| `issue_25617_sample_sheet_narrow_26_0` | Layout only |
| #25546 (open, `dev`) | The same idea for running a workflow: refuse a request before anything is created. It doesn't touch fetch requests |
| #20831 (tracking issue) | Has an open item about showing that a column is optional. That is near K2 |
| #24407 (open, `release_26.1`) | Marks a tool's output collection as failed if its job fails without any element. Same function as the change for sheets that stay `new`, `collect_dynamic_outputs`, but another part of it, so it doesn't fix them |
| #24050, #20830 (merged) | A message for typed values of the wrong type, which were refused silently before, and the default of optional numbers in the editor |

No open PR touches `SampleSheetGrid.vue`, `SampleSheetWizard.vue` or `fetch.ts`.

## One branch or several

- **K:** small, mostly on the server. Best on a merge of J and C, or on C after C is in `release_26.2`.
- **K2:** larger and riskier. After K.
- **The sheet that stays `new`** is solved for the form by K. For other clients it needs a change where the results of jobs are collected. That is the riskiest piece of K, as it runs for every import that fails there, so I would leave it out or keep it as the last commit.

## Oldest release

25.1, where sample sheets are new. From the code, 25.1, 26.0 and 26.1 have the same gaps. I recommend `release_26.2`, as C and J are there.

## Choices for the implementer of K

1. **Where to check:** on the server when the request arrives (proposed), or in the sheet too? Length and range can be checked in the sheet safely. Regular expressions can't, as they are Python's.
2. **Mark the cells?** The error can carry the cells as data. I would start with the message only.
3. **Release or `dev`:** a request that fails later today is answered with an error 400 instead of 200. I think that is fine in 26.2, as no import that works is refused with the limits above.
4. **How many cells to name,** if a whole column is wrong?
5. **The job's own message:** also show it in the form for imports that only the job can check? It is small, and helps the other import forms.

## K2: cells that nobody filled in

For a row of its own. Nothing here was prepared.

- **Required text** left empty is imported as `""`. Every source does this except Excel, where the cell is refused.
- **Required numbers** start as 0 if the workflow file gives no default.
- **Yes or no** starts as "no", required or optional, unless the workflow says "No default value".

What John would have to decide:

1. **Is an empty text an answer to a required column?** I think the form should say no and name the cell. The server could stay as it is, so that other clients keep working.
2. **Should a required number start empty?** I think yes. Workflows from the editor already do that.
3. **Should an optional yes or no cell start empty?** J's agents and I think yes, as the sheet says "no" for a sample nobody answered for. It changes what is stored.
4. **Should a required yes or no cell start empty too?** A checkbox can't show "not answered", so this asks for another kind of cell.

**A trap for 3:** the grid only draws a checkbox if the column starts with a value. With no value in the first row, the cells of the whole column are plain text, and `true` has to be typed (seen in the browser). The column has to be declared as yes or no.

## Not included

- **No field for validators in the workflow editor.** A feature. `FormColumnDefinition.vue` has a note that it is planned. The fix doesn't need it.
- **Any word that isn't true is read as "no"** in a yes or no column of a text file. Row J3 is near it.

## Review

A fresh subagent checked the proposal against the code, the PRs and the logs, in one round. The premise held, and it found no duplicate. It corrected the claim that no working request would be refused, by comparing the trial with the code of the job, and limited the proposed check. It also corrected what was seen in the browser and what wasn't.

Left over: the steps to reproduce were never run without row C's branch.
