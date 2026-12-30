Run via Claude Fable 5.2 at default effort.

# Review of the second re-scope changes

The review found no correctness problem in the second expansion (nested report selectors and the collection Report tab test), and I changed nothing in response. It read the branch at `727782ab34b` by ref and ran nothing.

## Not acted on

- **`client/src/utils/navigation/schema.ts` is not regenerated.** It has no `report` member under invocations. Nothing reads it in the Python tests, and it is already behind on `dev` (two neighbouring invocation selectors are missing), so regenerating would pull unrelated drift into the branch.
- **`REPORT_LIST_TEST_DATA` is a module constant used once.** No existing fixture fits: the one with the same body is keyed for another input name. Left as is.
- **`_open_report_tab` has no return annotation.** The test modules rarely annotate component returns.

<details>
<summary>Full review</summary>

- The diff is three files: `navigation.yml` (six flat selectors out, an `invocations.report` sub-component with eight selectors in), `test_workflow_run.py` (three lines) and `test_workflow_invocation_details.py` (helper, new test, test data).
- `invocations.report._` is the only working form: the root template fills `${_}` for its children, as `tour.popover._` does, and a call merges `label` and `id` on top.
- No reference to the removed flat names remains in `lib`, `client/src` or `test`, at the head or in any of the 17 commits. The branch does not touch the stock tours.
- Each of the three report commits stands alone: every selector added in a commit is used in that commit, and the messages match.
- The id `dataset_collection-<encoded id>` is right for input and output: both render through the history content item, whose root id is its content type and id, and a collection's content type is `dataset_collection`.
- `data-label` falls through to the item's root element; the input label is the step label and the output label is the `output_collections` key.
- `invocation["inputs"]` holds exactly one entry for this workflow, and `output_collections["wf_output_1"]` is the right key (the mapped output is an implicit collection; `outputs` is empty).
- The test cannot pass with an empty table or the wrong collection: each selector needs the report root, the right table, the right label row and this run's collection id. A failed load renders an alert with no id. `_open_report_tab` asserts the invocation id is in the URL. The test does not check the collection's name or element count.

</details>
