# Initial implementation debrief

Base `release_26.2` (`6452a70cad8`), head `2bc5b95a342`, two commits: baseline tests, then the fix.

**What it does:** if the workflow run form would start two or more required inputs on the same dataset or collection, it leaves all of them empty. **Run** then waits until each has a choice. Nothing else changes: single inputs, inputs that start on different items, optional inputs, tool forms and tool steps.

## How

- **Server:** `_workflow_to_dict_run` looks at all data and collection inputs of the workflow at the end. If several have the same first option, it sends no value and `default_to_first_option: false`, the attribute from #25255.
- **Client:** `FormData` respects that attribute. Before, it filled the input again by itself.

## Choices

- **The first option counts, not the value the server picks.** For collections, the server picks without looking at the collection type. The form then shows the first option instead.
- **Items are compared by kind and number (hid).** A converted dataset has its own id but the number of its source. With ids, a fasta file and its tabular version would count as two datasets.
- **The dead selector `validation_error` in `navigation.yml` became `input_error`.** It had no user and matched nothing.

## Checked

- **Before the fix, in the browser:** both table inputs start on `3: results.tabular`, with a tick in the simple form, and **Run** is open.
- **After:** both are empty and marked as required, in the simple and the expanded form. `genome` is still filled. The run works once both are chosen.
- The new API tests pass, with CI's strict check on. All 198 Vitest tests of `FormData`, `FormDisplay` and the run form pass.

## Snapshot

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/run_form_repeated_datasets_26_2/differential-review/snapshots/20270102T022321Z-implementation-2bc5b95a342f.json
  implementation @ 2bc5b95a342f vs origin/release_26.2 (merge-base 6452a70cad88)
  first snapshot: 2 commits, 10 files, 18 hunks
```
