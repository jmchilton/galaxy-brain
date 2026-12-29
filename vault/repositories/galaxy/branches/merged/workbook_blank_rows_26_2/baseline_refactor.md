Run via Fable 5.2 (claude-fable-5-2) at low effort.

No refactoring of the base branch was performed.

## Why the history was left alone

The branch stays at two commits on `origin/release_26.2` (fe84c387a65): `ea353db7388` "Baseline tests ..." and `d19f6b3acf9`, the fix. This is the second round, after the re-scope. Four candidates were weighed, two of them new since round 1 (`earlier_drafts/1/baseline_refactor.md`).

### `ReadOnlyWorkbook.iter_numbered_rows` ahead of the fix (new)

The method has two parts, and neither makes a refactor commit.

- **The default on `ReadOnlyWorkbook`** enumerates `iter_rows` from 1, so it could be put under the two base `_load_row_data` loops without changing results. But the fix deletes both loops and replaces them with `read_data_rows`, so the rewired loop lines would be in neither the base nor the final tree. Adding the default with no caller instead would be a commit of dead code. All that would carry over is the seven-line default itself.
- **The `ExcelReadOnlyWorkbook` override** leaves out rows that hold no value. Both base loops stop at the first row whose link or first cell is empty, so with the override under them they would read past blank rows they stop at today. The override is therefore part of the fix and cannot go ahead of it.

### The `_sniff_sample` change as its own commit (new)

Leaving blank lines out of the delimiter sample changes behavior, so it is a fix and not a refactor. It was also checked as a separate fix commit ahead of the main one, in a scratch worktree, and it does not stand alone.

- With only this change on the base lib, none of the fix commit's tests starts passing. The one test that needs it, `test_parse_skips_blank_lines_in_text_workbook[   ]`, still fails, now with `KeyError: 'name'` raised from the base loop, which takes the spaces-only line for a data row.
- The base's "Baseline tests" still pass with it (142 passed), so the commit would be valid, but it would have no test of its own and would only swap one base failure for another.
- In the final tree the change is needed: without it the same test is the only failure (1 failed, 161 passed).

The sniff change and `read_data_rows` only handle a spaces-only line together, so they belong in one commit.

### A shared row-reading helper with base behavior (from round 1)

Round 1 rejected a first commit adding `read_data_rows` with the base's stop-at-first-blank behavior. The reasons still hold after the re-scope, and the re-scope adds one.

- The two base loops stop on different conditions. The fetch loop has a length guard and the sample sheet loop does not, so a shared helper would either change base behavior or carry a flag for a difference the fix removes.
- Nothing of that helper's body would survive. The fix replaces its signature, its emptiness test and its control flow: the base breaks at the first empty row, and the final code skips blank rows, collects incomplete ones and raises.
- The final helper now iterates `iter_numbered_rows`, whose Excel override cannot sit under base behavior (above), so the intermediate helper would also have to iterate differently from the final one.

### Test helper extraction (from round 1)

There is still nothing to move. The fix commit adds 146 lines to the two test files, all of them tests of the new behavior and the helpers only those tests use. The helpers the baseline tests use are already in the "Baseline tests" commit.

## State

No commits were created, amended or reordered. HEAD is still `d19f6b3acf9`, so `git diff d19f6b3acf9 HEAD` is empty. The checks above ran in a scratch worktree that has been removed; the working tree was not touched.

Test command for all runs: `PYTHONPATH=lib pytest -p no:postgresql test/unit/app/tools/test_fetch_workbooks.py test/unit/data/dataset_collections/`.

| Tree | Result |
| --- | --- |
| `ea353db7388` (baseline tests on the base lib) | 142 passed |
| `ea353db7388` plus only the `_sniff_sample` change | 142 passed |
| Base lib plus only the `_sniff_sample` change, with the tests of `d19f6b3acf9` | 20 failed, 142 passed |
| `d19f6b3acf9` without the `_sniff_sample` change | 1 failed, 161 passed |

The full suite was not re-run on an unmodified `d19f6b3acf9` in this step.
