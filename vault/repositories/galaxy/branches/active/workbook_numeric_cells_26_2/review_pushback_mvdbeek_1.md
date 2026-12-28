# mvdbeek review 1 (#25540, approved 2026-12-28 at `1da1c333ef8`)

No contention and nothing to push back on. Three of four points fixed at `3d0c02c5d27`; the fourth waits for merge order, as mvdbeek suggested. Nothing posted on the PR yet.

1. **`NaN`, `inf` and `1e999` lost in float columns** (`sample_sheet_workbook.py`): fixed in `e382836a753`. Reproduced: all three became `null` in the JSON response, from Excel and text files alike. They now stay text, which validation rejects.
2. **`repr` gives 17 digits, Excel shows 15** (`workbook_util.py`): fixed in `3d0c02c5d27` with `format(value, ".15g")`. Text columns only; numbers in typed columns are not rounded.
3. **Docstring overstates "the same result"**: fixed in `3d0c02c5d27`, with the `50%` example.
4. **`_load_row_data` annotation** (`fetch/workbooks.py`): agreed, not done. A trial merge with #25538 at `313259f3ac3` shows it adds a second conflict, in the function #25538 rewrites. Do it in whichever of the two merges last: `list[dict[str, Any]]` for the return type and `rows`, `dict[str, Any]` for `parsed_row`.

## Side effect of point 1

A text file with `NaN` in an optional float column used to load with an empty value and is now rejected when the collection is created. mvdbeek asked for both kinds of file. The live PR description says a text file is "read as before, with one fix", so it needs the edit already made in [pr_description.md](pr_description.md).

## Draft replies (inline, not posted)

Each ends with the marker line `***Posted by agent [gx_branches](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/gx_branches/AGENTS.md) using model Opus 5.6 on John's behalf.***`

1. Non-finite numbers (5075615572): "Fixed in e382836a753, for both kinds of file: a number that isn't finite stays text, so validation reports it."
2. 15 digits (5075615582): "Fixed in 3d0c02c5d27 with `.15g`. Only text columns are affected; a number in a typed column keeps its full value."
3. Docstring (5075615584): "Fixed in 3d0c02c5d27, with your `50%` example."
4. Annotation (5075615593): "Agreed. Changing it here adds a conflict with #25538, so I'll do it in whichever of the two merges last."
