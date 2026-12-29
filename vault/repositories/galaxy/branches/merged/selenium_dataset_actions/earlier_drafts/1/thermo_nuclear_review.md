Run via Claude Fable 5.2 at default effort.

# Thermo-nuclear code quality review: selenium_dataset_actions

The review found no structural problem and no simplification that would remove a helper, selector group or branch. It raised eight smaller points; I acted on three and left five. The branch is still seven commits, one test each, now `120df72f9aa..e6215fa4b66` on `395f2e4ecab` (was head `8162498cd82`). Nothing was pushed.

Acted on:

- **Show Related Items helper used in one of two places** (commit `85c04dd699a`). `test_history_related_filter_copied_history` still clicked `highlight_button` directly while its sibling test used the new `history_panel_item_show_related`. Both now use the helper.
- **`edit_dataset_convert` picks its option differently from `edit_dataset_datatype`, with no reason given** (commit `97ed15e47ba`). The reason is real: conversion options are labelled `csv (using 'Convert tabular to CSV')`, so `select_set_value`, which matches on text, can't pick one exactly. A comment in the helper now says so.
- **`submit_email_report` was untyped** (commit `120df72f9aa`). It is now `(self, message: str) -> str`, like the other new helpers.

## Not acted on

- **One-line helpers** (`history_panel_item_show_related`, `history_panel_filter_text`, `datasets_list_search`). They are thin wrappers, which the review prompt flags. `NavigatesGalaxy` already has the same kind on `dev` (`history_panel_item_delete`, `history_panel_item_undelete`), and these names are the driver vocabulary the standing `galaxy_ui_driver` branch builds on.
- **The debounce wait sits in the Datasets list test, not in a helper.** `datasets_list_search` can't know how many rows the search should leave, so the wait for the second row to go has to be where the expectation is. Reading every row in one pass would need raw CSS in Python instead of `navigation.yml` selectors.
- **`datasets` selectors repeat the table id** (`table`, `rows`, `cell`, `history_name`). Nesting them under a `_` selector would save three repeats and leave `activity`, `search_input` and `no_match` outside it. The neighbouring `histories` section is flat too.
- **`datasets_list_rows` returns plain dicts.** A named tuple would type the row, but the one caller compares against literal dicts and nothing else reads the fields.
- **`edit_dataset_attributes` is assigned early in `test_history_dataset_change_datatype`**, twelve lines before its use. Cosmetic.

No file crossed 1,000 lines because of this branch. `navigates_galaxy.py` was already 4,159 lines and grows by 62; helpers conventionally go there.

<details>
<summary>Details</summary>

### Scope reviewed

`git diff 395f2e4ecab 8162498cd82`: 11 files, 279 insertions, 13 deletions. Four Vue components gain ids or classes, `navigation.yml` gains 35 lines, `navigates_galaxy.py` gains 10 helpers, and five test files gain seven tests.

### Findings, in the prompt's priority order

1. **Structural regressions: none.** The client changes are ids, classes and one wrapping `<span>`. No conditionals, flags or modes were added to existing flows. `navigate_to_dataset_error` lost an inline selector to `navigation.yml`, which is an improvement.
2. **Missed simplification: none found.** I looked for one in three places.
   - *The two Datatypes helpers.* Could both use `select_set_value`, or both click an option by `data-option-value`? No. The conversion labels differ from their values (see above), and the datatype list has hundreds of options, where `select_set_value`'s type-then-pick is the established way (37 callers). Two mechanisms are warranted; the missing explanation was the defect. Fixed with a comment.
   - *`datasets_list_rows`.* It counts rows, then waits on each cell by index, which is why the test needs an explicit wait after a search. A single-pass read would remove that wait, but only by finding child cells with CSS written in Python. Not better.
   - *`_assert_success_alert` and `_click_and_assert_success_alert`.* The split is the minimum: the new helpers click inside `NavigatesGalaxy`, so the tests need the assertion without the click.
3. **Spaghetti or branching growth: none.** No new `if` in any existing function.
4. **Boundaries and types.**
   - `submit_email_report(self, message)` had no annotations. Fixed.
   - `datasets_list_rows() -> list[dict[str, str]]` is an ad-hoc shape. Left; see above.
5. **File size.** No threshold crossed by this branch.
6. **Modularity and abstraction.**
   - `history_panel_item_show_related` replaced one of two identical direct clicks in `test_history_related_filter.py`. Fixed.
   - `history_panel_filter_text` has one caller, and the same test reads the same input directly a few lines later because it also needs the element for `send_keys`. Left as driver vocabulary.
   - `history_panel_item_show_error` and `navigate_to_dataset_error` both reach the error page, by different UI routes (bug icon, dataset tab). Both routes are real and each has a test.
7. **Legibility.**
   - `datasets` selectors repeat `#g-table-dataset-table`. Left.
   - The early `edit_dataset_attributes` assignment. Left.

### Verdict against the approval bar

Passes. None of the presumptive blockers applies: no incidental complexity a restructuring would delete, no file pushed past 1,000 lines, no ad-hoc branching, no scattered feature checks, no cast-heavy contract, no duplicated canonical helper (the Codex review had already removed two).

### Runs on the final head `e6215fa4b66` (Playwright, headless, one at a time)

| Target | Result |
|---|---|
| `test_history_related_filter.py` (both tests) | 2 passed |
| `test_dataset.py::test_history_dataset_convert_datatype` | 1 passed |
| `test/integration_selenium/test_dataset_error_report.py` (own Galaxy on :8190, Vite :5280) | 1 passed, 54s |

The first two rows were one `.venv/galaxy_e2e.sh run`, 3 passed in 121s. The other four tests on the branch were not rerun: their code, selectors and helpers did not change in this step.

`ruff`, `black --check` and `isort --check` pass on `navigates_galaxy.py` and `test_history_related_filter.py`. No client file changed, so no vitest, eslint or prettier run was needed; the branch's client files were touched after the rebase for Vite.

</details>
